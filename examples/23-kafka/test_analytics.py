import unittest

from analytics import summarize


class SummaryTests(unittest.TestCase):
    def test_duplicates_and_cancel(self):
        lines = [
            'B42:{"event_id":"e1","type":"booking.confirmed"}',
            'B42:{"event_id":"e1","type":"booking.confirmed"}',
            'B42:{"event_id":"e2","type":"booking.cancelled"}',
        ]
        self.assertEqual(summarize(lines), {"booking.confirmed": 1, "booking.cancelled": 1})

    def test_empty_input(self):
        self.assertEqual(summarize([]), {"booking.confirmed": 0, "booking.cancelled": 0})
