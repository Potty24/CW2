import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

spec = importlib.util.spec_from_file_location(
    "seat_booking", SRC_DIR / "Seat Booking.py"
)
seat_booking = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seat_booking)


class SeatBookingTests(unittest.TestCase):
    def mock_records(self, path):
        if path.name == "schedule.json":
            return [{
                "id": 1,
                "performer_id": 1,
                "stage_id": 1,
                "date": "2026-06-20",
                "start_time": "18:00",
                "end_time": "19:00",
            }]
        if path.name == "stage.json":
            return [{"id": 1, "name": "Main", "capacity": 20, "location": "North"}]
        if path.name == "ticket.json":
            return [{"id": 1, "name": "Weekend", "price": 20.0, "quantity": 5}]
        if path.name == "booking.json":
            return []
        return []

    def test_seat_generation_uses_stage_capacity(self):
        seats = seat_booking.generate_seats(12)
        self.assertEqual(seats[0], "A1")
        self.assertEqual(seats[-1], "B2")
        self.assertEqual(len(seats), 12)

    def test_duplicate_seat_is_rejected(self):
        existing = [{
            "id": 1,
            "performance_id": 1,
            "ticket_id": 1,
            "seat": "A1",
            "visitor_name": "Sam",
            "visitor_email": "sam@example.com",
            "status": "Booked",
        }]

        with patch.object(seat_booking, "load_json", side_effect=self.mock_records):
            booking, message = seat_booking.reserve_seat(
                1, 1, "A1", "Alex", "alex@example.com", existing
            )

        self.assertIsNone(booking)
        self.assertIn("already booked", message)

    def test_seat_reservation_requires_valid_email(self):
        with patch.object(seat_booking, "load_json", side_effect=self.mock_records):
            booking, message = seat_booking.reserve_seat(
                1, 1, "A2", "Alex", "invalid-email", []
            )

        self.assertIsNone(booking)
        self.assertIn("email", message)


if __name__ == "__main__":
    unittest.main()
