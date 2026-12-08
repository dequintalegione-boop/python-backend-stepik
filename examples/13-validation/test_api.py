import unittest
from fastapi.testclient import TestClient
from main import make_app


class ApiTests(unittest.TestCase):
    def test_create_and_delete(self):
        with TestClient(make_app()) as client:
            response = client.post("/bookings", json={"slot": "Y01", "participant": "Анна"})
            self.assertEqual(response.status_code, 201)
            booking_id = response.json()["id"]
            self.assertEqual(client.get(f"/bookings/{booking_id}").status_code, 200)
            self.assertEqual(client.delete(f"/bookings/{booking_id}").status_code, 204)
            self.assertEqual(client.get(f"/bookings/{booking_id}").status_code, 404)

    def test_invalid_and_duplicate(self):
        with TestClient(make_app()) as client:
            response = client.post("/bookings", json={"slot": "BAD", "participant": ""})
            self.assertEqual(response.status_code, 422)
            data = {"slot": "Y01", "participant": "Анна"}
            self.assertEqual(client.post("/bookings", json=data).status_code, 201)
            self.assertEqual(client.post("/bookings", json=data).status_code, 409)
