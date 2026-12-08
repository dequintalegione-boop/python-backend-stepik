import concurrent.futures
import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from booking_app import connection, deliver_pending, make_app


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "lab.sqlite3"
        self.client = TestClient(make_app(self.path))
        self.addCleanup(self.client.close)
        self.admin = self.register_and_login("organizer", promote=True)
        self.ana = self.register_and_login("anna")
        self.bob = self.register_and_login("boris")
        self.slot = self.client.post(
            "/slots",
            headers=self.admin,
            json={"title": "Yoga", "starts_at": "2030-01-15T12:00:00+05:00", "capacity": 1},
        )
        self.assertEqual(self.slot.status_code, 201)
        self.slot = self.slot.json()["id"]

    def register_and_login(self, username, promote=False):
        data = {"username": username, "password": username + "-LocalDemoOnly"}
        self.assertEqual(self.client.post("/register", json=data).status_code, 201)
        if promote:
            with connection(self.path, write=True) as conn:
                conn.execute("UPDATE users SET role='organizer' WHERE username=?", (username,))
        result = self.client.post("/login", json=data)
        self.assertEqual(result.status_code, 200)
        return {"Authorization": "Bearer " + result.json()["access_token"]}

    def book(self, user, key, slot=None):
        return self.client.post(
            "/bookings",
            headers={**user, "Idempotency-Key": key},
            json={"slot_id": self.slot if slot is None else slot},
        )

    def test_booking_replay_and_ownership(self):
        first = self.book(self.ana, "k-1")
        self.assertEqual(first.status_code, 201)
        booking_id = first.json()["id"]
        again = self.book(self.ana, "k-1")
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.json()["id"], booking_id)
        self.assertEqual(self.book(self.ana, "k-1", self.slot + 1).status_code, 409)
        self.assertEqual(self.book(self.bob, "other").status_code, 409)
        self.assertEqual(self.client.delete(f"/bookings/{booking_id}", headers=self.bob).status_code, 404)
        for _ in range(2):
            self.assertEqual(self.client.delete(f"/bookings/{booking_id}", headers=self.ana).status_code, 204)
        self.assertEqual(self.client.get("/slots").json()[0]["free"], 1)

    def test_two_people_one_slot(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            result = list(pool.map(lambda user: self.book(user, "same-text").status_code, [self.ana, self.bob]))
        self.assertEqual(sorted(result), [201, 409])
        self.assertEqual(self.client.get("/slots").json()[0]["free"], 0)

    def test_failed_delivery_then_recovery(self):
        self.assertEqual(self.book(self.ana, "k-1").status_code, 201)
        with self.assertRaises(RuntimeError):
            deliver_pending(self.path, simulate_failure=True)
        restarted = TestClient(make_app(self.path))
        with restarted:
            self.assertEqual(restarted.get("/slots").json()[0]["free"], 0)
        self.assertEqual(deliver_pending(self.path), 1)
        self.assertEqual(deliver_pending(self.path), 0)
        with connection(self.path) as conn:
            data = conn.execute("SELECT payload FROM demo_deliveries").fetchall()
        self.assertEqual(len(data), 1)
        self.assertEqual(json.loads(data[0]["payload"])["type"], "booking.confirmed")

    def test_permissions_and_timezone(self):
        self.assertEqual(self.client.post("/bookings", json={"slot_id": self.slot}, headers={"Idempotency-Key": "x"}).status_code, 401)
        self.assertEqual(self.client.post("/slots", headers=self.ana, json={"title": "x", "starts_at": "2030-01-15T00:00:00Z", "capacity": 1}).status_code, 403)
        self.assertEqual(self.client.post("/slots", headers=self.admin, json={"title": "x", "starts_at": "2030-01-15T00:00:00", "capacity": 1}).status_code, 422)
        self.assertEqual(self.client.get("/slots").json()[0]["starts_at"], "2030-01-15T07:00:00+00:00")
        self.assertEqual(self.client.get("/ready").status_code, 200)
