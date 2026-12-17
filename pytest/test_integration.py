import importlib.util
import sys
import unittest
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

spec = importlib.util.spec_from_file_location(
    "integration", SRC_DIR / "Integration.py"
)
integration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integration)


class IntegrationTests(unittest.TestCase):
    def test_familiar_date_and_time_are_saved_in_standard_format(self):
        performance, message = integration.add_performance(
            1, 1, "20/06/2026", "6:30 PM", "7:30 PM", []
        )
        self.assertEqual(performance["date"], "2026-06-20")
        self.assertEqual(performance["start_time"], "18:30")
        self.assertEqual(performance["end_time"], "19:30")
        self.assertIn("scheduled", message.lower())

    def test_time_without_minutes_is_accepted(self):
        performance, message = integration.add_performance(
            1, 1, "20/06/2026", "6 PM", "7 PM", []
        )
        self.assertEqual(performance["start_time"], "18:00")
        self.assertEqual(performance["end_time"], "19:00")
        self.assertIn("scheduled", message.lower())

    def test_overlapping_stage_is_rejected(self):
        schedule = [{
            "id": 1, "performer_id": 1, "stage_id": 1,
            "date": "2026-06-20", "start_time": "18:00", "end_time": "19:00",
        }]
        performance, message = integration.add_performance(
            2, 1, "2026-06-20", "18:30", "19:30", schedule
        )
        self.assertIsNone(performance)
        self.assertIn("stage", message.lower())

    def test_overlapping_performer_is_rejected_on_another_stage(self):
        schedule = [{
            "id": 1, "performer_id": 1, "stage_id": 1,
            "date": "2026-06-20", "start_time": "18:00", "end_time": "19:00",
        }]
        performance, message = integration.add_performance(
            1, 2, "2026-06-20", "18:30", "19:30", schedule
        )
        self.assertIsNone(performance)
        self.assertIn("performer", message.lower())

    def test_back_to_back_performances_are_allowed(self):
        schedule = [{
            "id": 1, "performer_id": 1, "stage_id": 1,
            "date": "2026-06-20", "start_time": "18:00", "end_time": "19:00",
        }]
        performance, message = integration.add_performance(
            2, 1, "2026-06-20", "19:00", "20:00", schedule
        )
        self.assertIsNotNone(performance)
        self.assertIn("scheduled", message.lower())

    def test_duplicate_pitch_allocation_is_rejected(self):
        allocations = []
        first, first_message = integration.allocate_vendor(
            1, "A1", "2026-06-20", allocations
        )
        second, second_message = integration.allocate_vendor(
            2, "A1", "2026-06-20", allocations
        )
        self.assertIsNotNone(first)
        self.assertIn("allocated", first_message.lower())
        self.assertIsNone(second)
        self.assertIn("allocated", second_message.lower())

    def test_pitch_allocation_is_case_insensitive(self):
        allocations = []
        integration.allocate_vendor(1, "A1", "2026-06-20", allocations)
        allocation, message = integration.allocate_vendor(
            2, " a1 ", "2026-06-20", allocations
        )
        self.assertIsNone(allocation)
        self.assertIn("allocated", message.lower())


if __name__ == "__main__":
    unittest.main()
