
"""Unit tests for Member 3's feedback management functionality."""

import unittest
from unittest.mock import patch

from modules import management


DATA = [
    {
        "id": "FB001",
        "name": "Ajmal",
        "category": "Product Quality",
        "rating": 5,
        "comment": "Excellent product",
        "date": "2026-11-21",
        "status": "New",
        "needs_attention": False,
    },
    {
        "id": "FB002",
        "name": "Sara",
        "category": "Delivery",
        "rating": 2,
        "comment": "Late delivery",
        "date": "2026-11-22",
        "status": "Under Review",
        "needs_attention": True,
    },
    {
        "id": "FB003",
        "name": "Rahul",
        "category": "Customer Service",
        "rating": 3,
        "comment": "Average support",
        "date": "2026-11-23",
        "status": "Resolved",
        "needs_attention": False,
    },
]


class TestManagement(unittest.TestCase):

    def test_priority_mapping(self):
        self.assertEqual(management.get_priority(1), "High")
        self.assertEqual(management.get_priority(2), "High")
        self.assertEqual(management.get_priority(3), "Medium")
        self.assertEqual(management.get_priority(4), "Low")
        self.assertEqual(management.get_priority(5), "Low")

    def test_invalid_priority(self):
        self.assertEqual(management.get_priority(0), "Unknown")
        self.assertEqual(management.get_priority(6), "Unknown")
        self.assertEqual(management.get_priority("invalid"), "Unknown")

    def test_sentiment_mapping(self):
        self.assertEqual(management.get_sentiment(1), "Negative")
        self.assertEqual(management.get_sentiment(2), "Negative")
        self.assertEqual(management.get_sentiment(3), "Neutral")
        self.assertEqual(management.get_sentiment(4), "Positive")
        self.assertEqual(management.get_sentiment(5), "Positive")

    def test_search_by_id(self):
        result = management.search_feedback(DATA, "FB002")
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_search_by_name_case_insensitive(self):
        result = management.search_feedback(DATA, "sArA")
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_search_by_comment(self):
        result = management.search_feedback(DATA, "late")
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_search_by_category(self):
        result = management.search_feedback(DATA, "delivery")
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_empty_search_returns_all_records(self):
        self.assertEqual(management.search_feedback(DATA, ""), DATA)

    def test_search_ignores_non_dictionary_records(self):
        result = management.search_feedback(
            DATA + [None, "invalid"], "Ajmal"
        )
        self.assertEqual([r["id"] for r in result], ["FB001"])

    def test_filter_by_rating(self):
        result = management.filter_feedback(DATA, rating=2)
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_filter_by_category(self):
        result = management.filter_feedback(
            DATA, category="delivery"
        )
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_filter_by_status(self):
        result = management.filter_feedback(
            DATA, status="Resolved"
        )
        self.assertEqual([r["id"] for r in result], ["FB003"])

    def test_filter_by_priority(self):
        result = management.filter_feedback(
            DATA, priority="High"
        )
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_filter_needs_attention_yes(self):
        result = management.filter_feedback(
            DATA, needs_attention="Yes"
        )
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_filter_needs_attention_no(self):
        result = management.filter_feedback(
            DATA, needs_attention="No"
        )
        self.assertEqual(
            [r["id"] for r in result],
            ["FB001", "FB003"],
        )

    def test_filter_by_multiple_conditions(self):
        result = management.filter_feedback(
            DATA,
            rating=2,
            category="Delivery",
            status="Under Review",
            priority="High",
            needs_attention="Yes",
        )
        self.assertEqual([r["id"] for r in result], ["FB002"])

    def test_invalid_rating_filter(self):
        self.assertEqual(
            management.filter_feedback(DATA, rating="invalid"),
            [],
        )

    def test_legacy_record_without_attention_flag(self):
        legacy = [dict(DATA[0])]
        legacy[0].pop("needs_attention")

        result = management.filter_feedback(
            legacy, needs_attention="No"
        )
        self.assertEqual([r["id"] for r in result], ["FB001"])

    @patch("modules.management.update_feedback", return_value=True)
    def test_update_status(self, mocked_update):
        result = management.update_feedback_status(
            "FB001", "Resolved"
        )
        self.assertTrue(result)
        mocked_update.assert_called_once_with(
            "FB001", {"status": "Resolved"}
        )

    def test_invalid_status_is_rejected(self):
        with self.assertRaises(ValueError):
            management.update_feedback_status("FB001", "Closed")

    @patch("modules.management.set_needs_attention", return_value=True)
    def test_update_attention_status(self, mocked_attention):
        result = management.update_attention_status("FB001", True)
        self.assertTrue(result)
        mocked_attention.assert_called_once_with("FB001", True)

    def test_attention_status_rejects_non_boolean(self):
        with self.assertRaises(ValueError):
            management.update_attention_status("FB001", "Yes")

    def test_empty_feedback_list(self):
        self.assertEqual(
            management.search_feedback([], "anything"), []
        )
        self.assertEqual(
            management.filter_feedback([], rating=5), []
        )


if __name__ == "__main__":
    unittest.main()
