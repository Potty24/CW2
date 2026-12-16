import importlib.util
import sys
import unittest
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

spec = importlib.util.spec_from_file_location(
    "performer_management", SRC_DIR / "Performer Management.py"
)
performers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(performers)


class PerformerTests(unittest.TestCase):
    def test_add_update_delete_performer(self):
        records = []
        performer = performers.add_performer(
            "Alex", "Rock", "alex@example.com", records
        )
        self.assertEqual(performer["id"], 1)

        updated = performers.update_performer(
            1, name="Alex Smith", records=records
        )
        self.assertEqual(updated["name"], "Alex Smith")
        self.assertTrue(performers.delete_performer(1, records))


if __name__ == "__main__":
    unittest.main()
