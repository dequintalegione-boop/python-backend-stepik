"""Small local teaching service. Not a public production authentication system."""

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    salt BLOB NOT NULL,
    password_hash BLOB NOT NULL,
    role TEXT NOT NULL DEFAULT 'member' CHECK(role IN ('member', 'organizer'))
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash BLOB PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    expires_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS slots (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    starts_at TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    free INTEGER NOT NULL CHECK(free BETWEEN 0 AND capacity)
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    slot_id INTEGER NOT NULL REFERENCES slots(id),
    active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0, 1))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking
    ON bookings (user_id, slot_id) WHERE active = 1;
CREATE TABLE IF NOT EXISTS request_keys (
    user_id INTEGER NOT NULL REFERENCES users(id),
    request_key TEXT NOT NULL,
    slot_id INTEGER NOT NULL REFERENCES slots(id),
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    PRIMARY KEY (user_id, request_key)
);
CREATE TABLE IF NOT EXISTS outbox (
    id TEXT PRIMARY KEY,
    payload TEXT NOT NULL,
    processed INTEGER NOT NULL DEFAULT 0 CHECK(processed IN (0, 1))
);
CREATE TABLE IF NOT EXISTS demo_deliveries (
    event_id TEXT PRIMARY KEY REFERENCES outbox(id),
    payload TEXT NOT NULL
);
"""


class Credentials(BaseModel):
    username: str = Field(pattern=r"^[a-zA-Z0-9_]{3,30}$")
    password: str = Field(min_length=12, max_length=128)


class SlotInput(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    starts_at: datetime
    capacity: int = Field(ge=1, le=100)


class BookingInput(BaseModel):
    slot_id: int = Field(ge=1)


@contextmanager
def connection(path, write=False):
    conn = sqlite3.connect(path, timeout=5, isolation_level=None)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        if write:
            conn.execute("BEGIN IMMEDIATE")
        yield conn
        if write:
            conn.commit()
    except Exception:
        if write:
            conn.rollback()
        raise
    finally:
        conn.close()


def password_hash(password, salt):
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**17, r=8, p=1, dklen=32, maxmem=256 * 1024 * 1024
    )


def token_hash(token):
    return hashlib.sha256(token.encode()).digest()


def make_event(conn, event_type, booking_id):
    event_id = secrets.token_hex(16)
    payload = {"event_id": event_id, "type": event_type, "version": 1, "booking_id": booking_id}
    conn.execute("INSERT INTO outbox (id, payload) VALUES (?, ?)", (event_id, json.dumps(payload)))


def deliver_pending(path, simulate_failure=False):
    """Settlement into local demo_deliveries, without real email or network."""
    if simulate_failure:
        raise RuntimeError("Demo transport unavailable")
    with connection(path, write=True) as conn:
        items = conn.execute("SELECT id, payload FROM outbox WHERE processed=0 ORDER BY rowid").fetchall()
        for row in items:
            conn.execute(
                "INSERT OR IGNORE INTO demo_deliveries (event_id,payload) VALUES (?,?)",
                (row["id"], row["payload"]),
            )
            conn.execute("UPDATE outbox SET processed=1 WHERE id=?", (row["id"],))
        return len(items)


def make_app(path):
    with connection(path) as conn:
        conn.executescript(SCHEMA)

    app = FastAPI(title="Booking lab")
    auth = HTTPBearer(auto_error=False)

    def user_of(auth_data: HTTPAuthorizationCredentials | None = Depends(auth)):
        if auth_data is None:
            raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
        with connection(path) as conn:
            row = conn.execute(
                "SELECT u.id, u.role FROM users u JOIN sessions s ON s.user_id=u.id "
                "WHERE s.token_hash=? AND s.expires_at>?",
                (token_hash(auth_data.credentials), int(time.time())),
            ).fetchone()
        if row is None:
            raise HTTPException(401, "Invalid session", headers={"WWW-Authenticate": "Bearer"})
        return row

    @app.get("/live")
    def live():
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        try:
            with connection(path) as conn:
                conn.execute("SELECT 1 FROM slots LIMIT 1").fetchone()
        except sqlite3.Error:
            raise HTTPException(503, "database unavailable")
        return {"status": "ready"}

    @app.post("/register", status_code=201)
    def register(data: Credentials):
        salt = secrets.token_bytes(16)
        digest = password_hash(data.password, salt)
        try:
            with connection(path, write=True) as conn:
                cur = conn.execute(
                    "INSERT INTO users (username,salt,password_hash) VALUES (?,?,?)",
                    (data.username, salt, digest),
                )
                return {"id": cur.lastrowid}
        except sqlite3.IntegrityError:
            raise HTTPException(409, "username unavailable")

    @app.post("/login")
    def login(data: Credentials):
        with connection(path) as conn:
            row = conn.execute("SELECT * FROM users WHERE username=?", (data.username,)).fetchone()
        digest = password_hash(data.password, row["salt"] if row is not None else bytes(16))
        if row is None or not hmac.compare_digest(digest, row["password_hash"]):
            raise HTTPException(401, "Invalid credentials")
        token = secrets.token_urlsafe(32)
        with connection(path, write=True) as conn:
            conn.execute(
                "INSERT INTO sessions VALUES (?,?,?)",
                (token_hash(token), row["id"], int(time.time()) + 3600),
            )
        return {"access_token": token, "token_type": "bearer"}

    @app.get("/slots")
    def list_slots():
        with connection(path) as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM slots ORDER BY starts_at,id")]

    @app.post("/slots", status_code=201)
    def add_slot(data: SlotInput, user=Depends(user_of)):
        if user["role"] != "organizer":
            raise HTTPException(403, "Organizer required")
        if data.starts_at.tzinfo is None or data.starts_at.utcoffset() is None:
            raise HTTPException(422, "starts_at must include a time zone")
        stamp = data.starts_at.astimezone(timezone.utc).isoformat()
        with connection(path, write=True) as conn:
            cur = conn.execute(
                "INSERT INTO slots (title,starts_at,capacity,free) VALUES (?,?,?,?)",
                (data.title, stamp, data.capacity, data.capacity),
            )
            return {"id": cur.lastrowid}

    @app.post("/bookings", status_code=status.HTTP_201_CREATED)
    def book(
        data: BookingInput,
        response: Response,
        request_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=100)],
        user=Depends(user_of),
    ):
        if user["role"] != "member":
            raise HTTPException(403, "Member required")
        with connection(path, write=True) as conn:
            prior = conn.execute(
                "SELECT slot_id, booking_id FROM request_keys WHERE user_id=? AND request_key=?",
                (user["id"], request_key),
            ).fetchone()
            if prior is not None:
                if prior["slot_id"] != data.slot_id:
                    raise HTTPException(409, "key used with different data")
                response.status_code = 200
                return {"id": prior["booking_id"], "replayed": True}
            exists = conn.execute("SELECT id FROM slots WHERE id=?", (data.slot_id,)).fetchone()
            if exists is None:
                raise HTTPException(404, "slot not found")
            prior_booking = conn.execute(
                "SELECT id FROM bookings WHERE slot_id=? AND user_id=? AND active=1",
                (data.slot_id, user["id"]),
            ).fetchone()
            if prior_booking is not None:
                raise HTTPException(409, "booking already active")
            taken = conn.execute(
                "UPDATE slots SET free=free-1 WHERE id=? AND free>0", (data.slot_id,)
            )
            if taken.rowcount != 1:
                raise HTTPException(409, "slot full")
            cur = conn.execute(
                "INSERT INTO bookings (user_id,slot_id) VALUES (?,?)", (user["id"], data.slot_id)
            )
            conn.execute(
                "INSERT INTO request_keys VALUES (?,?,?,?)",
                (user["id"], request_key, data.slot_id, cur.lastrowid),
            )
            make_event(conn, "booking.confirmed", cur.lastrowid)
            return {"id": cur.lastrowid, "replayed": False}

    @app.delete("/bookings/{booking_id}", status_code=204)
    def cancel(booking_id: int, user=Depends(user_of)):
        with connection(path, write=True) as conn:
            row = conn.execute(
                "SELECT id,slot_id,active FROM bookings WHERE id=? AND user_id=?",
                (booking_id, user["id"]),
            ).fetchone()
            if row is None:
                raise HTTPException(404, "booking not found")
            if row["active"]:
                conn.execute("UPDATE bookings SET active=0 WHERE id=?", (booking_id,))
                conn.execute("UPDATE slots SET free=free+1 WHERE id=?", (row["slot_id"],))
                make_event(conn, "booking.cancelled", booking_id)
        return Response(status_code=204)

    return app


DB = Path(os.environ.get("BOOKING_DB", "booking-lab.sqlite3"))

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["init", "promote", "deliver"])
    parser.add_argument("username", nargs="?")
    args = parser.parse_args()
    make_app(DB)
    if args.command == "promote":
        if not args.username:
            parser.error("promote requires username")
        with connection(DB, write=True) as conn:
            cur = conn.execute("UPDATE users SET role='organizer' WHERE username=?", (args.username,))
            if cur.rowcount != 1:
                raise SystemExit("user not found")
    if args.command == "deliver":
        print(f"processed {deliver_pending(DB)} demo event(s)")
