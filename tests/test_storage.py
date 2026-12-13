import json
import tempfile
import unittest
from pathlib import Path

from modules.farm_log_store import FarmLogStore, ACTIVITY_TYPES
from modules.farm_storage import FarmStorage

GOOD_PLAN = {
    "farmer_name": "Amina", "location": "Kano", "crop": "maize",
    "farm_size": 2.0, "planting_date": "2026-12-20",
}


class PlanStorageTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "plans.json"
        self.storage = FarmStorage(self.path)

    def tearDown(self):
        self.folder.cleanup()

    def test_empty_when_no_file(self):
        self.assertEqual(self.storage.load_plans(), [])

    def test_save_and_load_round_trip(self):
        self.storage.save_plan(dict(GOOD_PLAN))
        self.assertEqual(self.storage.load_plans()[0]["farmer_name"], "Amina")

    def test_corrupted_file_is_handled(self):
        self.path.write_text("{not json", encoding="utf-8")
        self.assertEqual(self.storage.load_plans(), [])

    def test_rejects_missing_fields_bad_crop_bad_date(self):
        for change in ({"farmer_name": ""}, {"crop": "banana"}, {"planting_date": "12/12/2026"}):
            with self.assertRaises(ValueError):
                self.storage.save_plan({**GOOD_PLAN, **change})
        self.assertEqual(self.storage.load_plans(), [])

    def test_delete_plan(self):
        self.storage.save_plan(dict(GOOD_PLAN))
        self.assertTrue(self.storage.delete_plan(0))
        self.assertFalse(self.storage.delete_plan(5))
        self.assertEqual(self.storage.load_plans(), [])

    def test_file_is_valid_json(self):
        self.storage.save_plan(dict(GOOD_PLAN))
        self.assertIsInstance(json.loads(self.path.read_text(encoding="utf-8")), list)


class LogStoreTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.store = FarmLogStore(Path(self.folder.name) / "logs.json")

    def tearDown(self):
        self.folder.cleanup()

    def test_add_and_extract_numbers_from_notes(self):
        entry = self.store.add_entry(
            "Amina · Kano · Maize", "Weeding", "2026-12-15", "12 mm rain, 34 °C at noon"
        )
        self.assertEqual(entry["rain_mm_noted"], [12.0])
        self.assertEqual(entry["temp_c_noted"], [34.0])
        self.assertEqual(len(self.store.load_logs()), 1)

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            self.store.add_entry("", "Weeding", "2026-12-15")
        with self.assertRaises(ValueError):
            self.store.add_entry("plot", "Dancing", "2026-12-15")
        with self.assertRaises(ValueError):
            self.store.add_entry("plot", ACTIVITY_TYPES[0], "15-12-2026")

    def test_delete_entry(self):
        entry = self.store.add_entry("plot", "Planting", "2026-12-15")
        self.assertTrue(self.store.delete_entry(entry["id"]))
        self.assertFalse(self.store.delete_entry("nope"))


if __name__ == "__main__":
    unittest.main()
