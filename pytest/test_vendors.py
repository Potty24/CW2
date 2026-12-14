import importlib.util
import sys
import unittest
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

spec = importlib.util.spec_from_file_location(
    "vendor_management", SRC_DIR / "Vendor Management.py"
)
vendors = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vendors)


class VendorTests(unittest.TestCase):
    def test_add_update_delete_vendor(self):
        records = []
        vendor = vendors.add_vendor("Pizza Co", "Pizza", "A1", records)
        self.assertEqual(vendor["id"], 1)

        updated = vendors.update_vendor(1, food_type="Italian", records=records)
        self.assertEqual(updated["food_type"], "Italian")
        self.assertTrue(vendors.delete_vendor(1, records))


if __name__ == "__main__":
    unittest.main()
