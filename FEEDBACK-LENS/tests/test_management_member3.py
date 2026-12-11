
"""Unit tests for Member 3's search, filters, and storage integration."""

import unittest
from unittest.mock import patch

import modules.management as management


DATA = [
    {
        "id": "FB001",
        "name": "Ajmal",
        "category": "Product Quality",
        "rating": 5,
        "comment": "Excellent product",
        "date": "2026-11-21",
        "status": "New",
    },
    {
        "id": "FB002",
        "name": "Sara",
        "category": "Delivery",
        "rating": 2,
        "comment": "Late delivery",
        "date": "2026-11-22",
        "status": "Under Review",
    },
    {
        "id": "FB003",
        "name": "Rahul",
        "category": "Service",
        "rating": 4,
        "comment": "Helpful support",
        "date": "2026-11-23",
        "status": "Resolved",
    },
]


class TestManagement(unittest.TestCase):

    def test_search_by_id(self):
        result = management.search_feedback(DATA, "FB001")
        self.assertEqual([item["id"] for item in result], ["FB001"])

    def test_search_by_name(self):
        result = management.search_feedback(DATA, "sara")
        self.assertEqual([item["name"] for item in result], ["Sara"])

    def test_search_by_comment(self):
        result = management.search_feedback(DATA, "late delivery")
        self.assertEqual([item["id"] for item in result], ["FB002"])

    def test_filter_by_rating(self):
        result = management.filter_feedback(DATA, rating=2)
        self.assertEqual([item["id"] for item in result], ["FB002"])

    def test_filter_by_category(self):
        result = management.filter_feedback(DATA, category="Delivery")
        self.assertEqual([item["id"] for item in result], ["FB002"])

    def test_filter_by_status(self):
        result = management.filter_feedback(DATA, status="Under Review")
        self.assertEqual([item["id"] for item in result], ["FB002"])

    @patch("modules.management.update_feedback", return_value=True)
    def test_update_status(self, mocked_update):
        self.assertTrue(
            management.update_feedback_status("FB001", "Resolved")
        )
        mocked_update.assert_called_once_with(
            "FB001", {"status": "Resolved"}
        )

    @patch("modules.management.delete_feedback", return_value=True)
    def test_delete_uses_member2_storage_function(self, mocked_delete):
        self.assertTrue(management.delete_feedback("FB001"))
        mocked_delete.assert_called_once_with("FB001")

    def test_empty_feedback_list(self):
        self.assertEqual(
            management.search_feedback([], "anything"), []
        )
        self.assertEqual(
            management.filter_feedback([], rating=5), []
        )

    def test_invalid_status_is_rejected(self):
        with self.assertRaises(ValueError):
            management.update_feedback_status("FB001", "Closed")


if __name__ == "__main__":
    unittest.main()
