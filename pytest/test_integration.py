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


if __name__ == "__main__":
    unittest.main()
