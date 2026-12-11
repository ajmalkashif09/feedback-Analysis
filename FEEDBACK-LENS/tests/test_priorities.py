
import csv
import io
import sys
from pathlib import Path

# Allow tests to import modules/priorities.py from the project root.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from modules.priorities import (
    get_priority,
    get_priority_counts,
    export_feedback_csv,
)


EXPECTED_HEADERS = [
    "id",
    "name",
    "category",
    "rating",
    "comment",
    "date",
    "status",
    "Priority",
    "Sentiment",
    "Needs Attention",
]


def test_rating_to_priority_mapping():
    assert get_priority(1) == "High"
    assert get_priority(2) == "High"
    assert get_priority(3) == "Medium"
    assert get_priority(4) == "Low"
    assert get_priority(5) == "Low"


def test_invalid_rating_raises():
    import pytest

    with pytest.raises(ValueError):
        get_priority(0)


def test_priority_counts():
    records = [
        {"rating": 1},
        {"rating": 2},
        {"rating": 3},
        {"rating": 4},
        {"rating": 5},
        {"rating": "bad"},
    ]

    assert get_priority_counts(records) == {
        "High": 2,
        "Medium": 1,
        "Low": 2,
    }


def test_csv_export_uses_current_schema():
    record = {
        "id": "1",
        "name": "A",
        "category": "Service",
        "rating": 2,
        "comment": "Needs attention",
        "date": "2026-11-29",
        "status": "Open",
        "needs_attention": True,
        "legacy_field": "should not export",
    }

    rows = list(
        csv.DictReader(
            io.StringIO(export_feedback_csv([record]))
        )
    )

    assert len(rows) == 1
    assert rows[0]["id"] == "1"
    assert rows[0]["name"] == "A"
    assert rows[0]["Priority"] == "High"
    assert rows[0]["Sentiment"] == "Negative"
    assert rows[0]["Needs Attention"] == "True"
    assert "legacy_field" not in rows[0]
    assert list(rows[0].keys()) == EXPECTED_HEADERS


def test_empty_csv_still_has_all_headers():
    result = export_feedback_csv([])

    header = next(csv.reader(io.StringIO(result)))

    assert header == EXPECTED_HEADERS


def test_legacy_record_defaults_needs_attention_to_false():
    record = {
        "id": "2",
        "name": "Legacy",
        "category": "Service",
        "rating": 4,
        "comment": "Good service",
        "date": "2026-11-29",
        "status": "Resolved",
    }

    rows = list(
        csv.DictReader(
            io.StringIO(export_feedback_csv([record]))
        )
    )

    assert rows[0]["Needs Attention"] == "False"
    assert rows[0]["Priority"] == "Low"
    assert rows[0]["Sentiment"] == "Positive"
