"""One local transaction, two durable changes, no actual notification."""
import json
import sqlite3

with sqlite3.connect(":memory:") as db:
    db.executescript(
        "CREATE TABLE bookings (id TEXT PRIMARY KEY); "
        "CREATE TABLE outbox (id TEXT PRIMARY KEY, payload TEXT NOT NULL);"
    )
    with db:
        db.execute("INSERT INTO bookings VALUES (?)", ("B42",))
        payload = {"type": "booking.confirmed", "booking_id": "B42", "version": 1}
        db.execute("INSERT INTO outbox VALUES (?,?)", ("event-demo", json.dumps(payload)))
    print(db.execute("SELECT id FROM bookings").fetchone()[0])
    print(db.execute("SELECT id FROM outbox").fetchone()[0])
