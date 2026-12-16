import importlib.util
import sys
import unittest
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

spec = importlib.util.spec_from_file_location(
    "ticket_management", SRC_DIR / "Ticket Management.py"
)
tickets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tickets)


class TicketTests(unittest.TestCase):
    def test_sale_cannot_exceed_available_quantity(self):
        records = [{"id": 1, "name": "Weekend", "price": 20.0, "quantity": 2}]
        ticket, message = tickets.sell_tickets(1, 3, records)
        self.assertIsNone(ticket)
        self.assertIn("Not enough", message)

    def test_successful_sale_reduces_quantity(self):
        records = [{"id": 1, "name": "Weekend", "price": 20.0, "quantity": 5}]
        ticket, message = tickets.sell_tickets(1, 2, records)
        self.assertEqual(ticket["quantity"], 3)
        self.assertIn("successful", message)


if __name__ == "__main__":
    unittest.main()
