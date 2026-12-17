import contextlib
import importlib.util
import io
import unittest
from pathlib import Path
from unittest.mock import patch


MAIN_FILE = Path(__file__).resolve().parent.parent / "main.py"
spec = importlib.util.spec_from_file_location("festival_main", MAIN_FILE)
if spec is None or spec.loader is None:
    raise ImportError(f"Could not load {MAIN_FILE}")
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


class BookingDisplayTests(unittest.TestCase):
    def run_cancelled_booking(self, answers):
        schedule = [{
            "id": 1,
            "performer_id": 2,
            "stage_id": 4,
            "date": "2027-06-20",
            "start_time": "18:00",
            "end_time": "19:30",
        }]
        performers = [{"id": 2, "name": "Silver Echo"}]
        stages = [{"id": 4, "name": "Main Stage", "capacity": 10}]
        tickets = [{
            "id": 1,
            "name": "Festival Day Pass",
            "price": 25.0,
            "quantity": 19,
        }]
        output = io.StringIO()

        with (
            patch("builtins.input", side_effect=answers),
            patch.object(app, "clear_screen"),
            patch.object(app.seat_booking, "get_schedule", return_value=schedule),
            patch.object(
                app.seat_booking,
                "get_available_seats",
                return_value=(["A2", "A3"], "Available seats."),
            ),
            patch.object(app.seat_booking, "get_tickets", return_value=tickets),
            patch.object(app.seat_booking, "reserve_seat") as reserve_seat,
            patch.object(app.performers, "get_performers", return_value=performers),
            patch.object(app.stages, "get_stages", return_value=stages),
            contextlib.redirect_stdout(output),
        ):
            app.visitor_booking_menu()

        self.assertIn("Booking cancelled", output.getvalue())
        reserve_seat.assert_not_called()

    def test_booking_can_be_cancelled_at_each_input_step(self):
        cancellation_inputs = [
            ["2", "cancel", "", "5"],
            ["2", "1", "1", "cancel", "", "5"],
            ["2", "1", "1", "1", "cancel", "", "5"],
            ["2", "1", "1", "1", "A2", "cancel", "", "5"],
            ["2", "1", "1", "1", "A2", "Taylor", "cancel", "", "5"],
        ]
        for answers in cancellation_inputs:
            with self.subTest(answers=answers):
                self.run_cancelled_booking(answers)

    def test_completed_booking_can_be_cancelled_by_seat_id(self):
        schedule = [{
            "id": 1,
            "performer_id": 2,
            "stage_id": 4,
            "date": "2027-06-20",
            "start_time": "18:00",
            "end_time": "19:30",
        }]
        booking = {
            "id": 2,
            "performance_id": 1,
            "seat": "A1",
            "visitor_name": "Taylor",
            "status": "Booked",
        }
        output = io.StringIO()

        with (
            patch("builtins.input", side_effect=["3", "1", "A1", "", "5"]),
            patch.object(app, "clear_screen"),
            patch.object(app, "load_json", return_value=[booking]),
            patch.object(app.seat_booking, "get_schedule", return_value=schedule),
            patch.object(app.seat_booking, "cancel_booking") as cancel_booking,
            patch.object(
                app.performers,
                "get_performers",
                return_value=[{"id": 2, "name": "Silver Echo"}],
            ),
            patch.object(
                app.stages,
                "get_stages",
                return_value=[{"id": 4, "name": "Main Stage"}],
            ),
            contextlib.redirect_stdout(output),
        ):
            cancel_booking.return_value = (booking, "Booking cancelled.")
            app.visitor_booking_menu()

        cancel_booking.assert_called_once_with("A1", performance_id=1)
        self.assertIn("A1 - Taylor", output.getvalue())
        self.assertIn("Cancelled seat A1", output.getvalue())

    def test_booking_menu_shows_show_seats_ticket_and_confirmation(self):
        schedule = [{
            "id": 1,
            "performer_id": 2,
            "stage_id": 4,
            "date": "2027-06-20",
            "start_time": "18:00",
            "end_time": "19:30",
        }]
        performers = [{
            "id": 2,
            "name": "Silver Echo",
            "genre": "Indie Rock",
            "contact": "silver.echo@example.com",
        }]
        stages = [{
            "id": 4,
            "name": "Main Stage",
            "capacity": 10,
            "location": "North Lawn",
        }]
        tickets = [{
            "id": 1,
            "name": "Festival Day Pass",
            "price": 25.0,
            "quantity": 19,
        }]
        booking = {
            "id": 2,
            "performance_id": 1,
            "ticket_id": 1,
            "seat": "A2",
            "visitor_name": "Taylor",
            "visitor_email": "taylor@example.com",
            "status": "Booked",
        }
        output = io.StringIO()

        with (
            patch("builtins.input", side_effect=[
                "2", "1", "1", "A2", "Taylor",
                "taylor@example.com", "", "5",
            ]),
            patch.object(app, "clear_screen"),
            patch.object(app.seat_booking, "get_schedule", return_value=schedule),
            patch.object(
                app.seat_booking,
                "get_available_seats",
                return_value=(["A2", "A3"], "Available seats."),
            ),
            patch.object(app.seat_booking, "get_tickets", return_value=tickets),
            patch.object(
                app.seat_booking,
                "reserve_seat",
                return_value=(booking, "Seat booked successfully."),
            ),
            patch.object(app.performers, "get_performers", return_value=performers),
            patch.object(app.stages, "get_stages", return_value=stages),
            contextlib.redirect_stdout(output),
        ):
            app.visitor_booking_menu()

        screen = output.getvalue()
        self.assertIn("Silver Echo - Main Stage", screen)
        self.assertIn("6:00 PM to 7:30 PM", screen)
        self.assertIn("[ X ]", screen)
        self.assertIn("[A2]", screen)
        self.assertIn("Available: 19", screen)
        self.assertIn("Booking number: 2", screen)
        self.assertIn("Ticket: Festival Day Pass", screen)

    def test_food_vendor_list_shows_food_and_pitch_details(self):
        vendor = {
            "id": 2,
            "name": "Fresh Bites",
            "food_type": "Street food",
            "pitch_location": "B1",
            "service_description": "Hot meals and drinks",
        }
        output = io.StringIO()

        with (
            patch.object(app.vendors, "get_vendors", return_value=[vendor]),
            contextlib.redirect_stdout(output),
        ):
            app.browse_food_vendors()

        screen = output.getvalue()
        self.assertIn("Fresh Bites", screen)
        self.assertIn("Street food", screen)
        self.assertIn("B1", screen)
        self.assertIn("Hot meals and drinks", screen)

    def test_visitor_menu_opens_food_vendor_list(self):
        with (
            patch("builtins.input", side_effect=["4", "5"]),
            patch.object(app, "clear_screen"),
            patch.object(app, "pause"),
            patch.object(app, "browse_food_vendors") as browse_vendors,
        ):
            app.visitor_booking_menu()

        browse_vendors.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
