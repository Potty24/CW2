import importlib.util
import sys
import unittest
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

spec = importlib.util.spec_from_file_location(
    "stage_management", SRC_DIR / "Stage Management.py"
)
stages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stages)


class StageTests(unittest.TestCase):
    def test_stage_capacity_is_numeric(self):
        stage = stages.add_stage("Main", "500", "North", [])
        self.assertEqual(stage["capacity"], 500)

    def test_update_stage_capacity(self):
        records = [{"id": 1, "name": "Main", "capacity": 500, "location": "North"}]
        stage = stages.update_stage(1, capacity="600", records=records)
        self.assertEqual(stage["capacity"], 600)


if __name__ == "__main__":
    unittest.main()
