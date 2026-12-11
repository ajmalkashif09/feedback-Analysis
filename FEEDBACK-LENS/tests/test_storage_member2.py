
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from modules import storage


class TestStoragePath(unittest.TestCase):

    def test_feedback_file_is_in_project_root(self):
        expected_path = (
            Path(storage.__file__).resolve().parent.parent / "feedback.json"
        )

        self.assertEqual(storage.FILE_PATH, expected_path)


class TestStorage(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_file = Path(self.temp_dir.name) / "feedback.json"

        self.path_patcher = patch.object(
            storage,
            "FILE_PATH",
            self.test_file,
        )

        self.path_patcher.start()

        self.addCleanup(self.path_patcher.stop)
        self.addCleanup(self.temp_dir.cleanup)

        self.test_data = [{
            "id": "FB001",
            "name": "Ajmal",
            "category": "Product Quality",
            "rating": 5,
            "comment": "Excellent product",
            "date": "2026-11-21",
            "status": "New",
        }]

        storage.save_feedback(self.test_data)

    def sample_input(self):
        return {
            "name": "Aman",
            "category": "Service",
            "rating": 4,
            "comment": "Good service",
        }

    def test_load_feedback(self):
        self.assertEqual(storage.load_feedback(), self.test_data)

    def test_missing_file_returns_empty_list(self):
        self.test_file.unlink()
        self.assertEqual(storage.load_feedback(), [])

    def test_invalid_json_returns_empty_list(self):
        self.test_file.write_text(
            "{invalid json",
            encoding="utf-8",
        )

        self.assertEqual(storage.load_feedback(), [])

    def test_add_feedback_creates_all_eight_fields(self):
        result = storage.add_feedback(self.sample_input())

        self.assertEqual(result, "FB002")

        record = storage.load_feedback()[1]

        self.assertEqual(
            set(record),
            {
                "id",
                "name",
                "category",
                "rating",
                "comment",
                "date",
                "status",
                "needs_attention",
            },
        )

        self.assertEqual(
            record["date"],
            date.today().isoformat(),
        )

        self.assertEqual(record["status"], "New")
        self.assertIs(record["needs_attention"], False)

    def test_add_generates_next_unique_id(self):
        self.assertEqual(
            storage.add_feedback(self.sample_input()),
            "FB002",
        )

        self.assertEqual(
            storage.add_feedback(self.sample_input()),
            "FB003",
        )

    def test_update_feedback(self):
        self.assertTrue(
            storage.update_feedback("FB001", {"rating": 3})
        )

        self.assertEqual(
            storage.load_feedback()[0]["rating"],
            3,
        )

    def test_update_status(self):
        self.assertTrue(
            storage.update_feedback("FB001", {"status": "Resolved"})
        )

        self.assertEqual(
            storage.load_feedback()[0]["status"],
            "Resolved",
        )

    def test_invalid_status_rejected(self):
        self.assertFalse(
            storage.update_feedback("FB001", {"status": "Closed"})
        )

    def test_update_cannot_change_id_or_date(self):
        self.assertFalse(
            storage.update_feedback("FB001", {"id": "FB999"})
        )

        self.assertFalse(
            storage.update_feedback("FB001", {"date": "2026-01-01"})
        )

    def test_delete_feedback(self):
        self.assertTrue(storage.delete_feedback("FB001"))
        self.assertEqual(storage.load_feedback(), [])

    def test_invalid_id(self):
        self.assertFalse(
            storage.update_feedback("FB999", {"rating": 3})
        )

        self.assertFalse(storage.delete_feedback("FB999"))

    def test_invalid_rating(self):
        data = self.sample_input()
        data["rating"] = 7

        self.assertFalse(storage.validate_feedback(data))

    def test_empty_name(self):
        data = self.sample_input()
        data["name"] = "   "

        self.assertFalse(storage.validate_feedback(data))

    def test_string_rating(self):
        data = self.sample_input()
        data["rating"] = "5"

        self.assertFalse(storage.validate_feedback(data))


if __name__ == "__main__":
    unittest.main()
