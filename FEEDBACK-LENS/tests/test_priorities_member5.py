
import csv
import io

import pytest

from modules.priorities import (
    export_feedback_csv,
    get_priority,
    get_priority_counts,
)


def test_rating_to_priority_mapping():
    assert get_priority(1) == "High"
    assert get_priority(2) == "High"
    assert get_priority(3) == "Medium"
    assert get_priority(4) == "Low"
    assert get_priority(5) == "Low"


def test_invalid_rating_raises():
    with pytest.raises(ValueError):
        get_priority(0)

    with pytest.raises(ValueError):
        get_priority(6)


def test_priority_counts():
    records = [
        {"rating": 1},
        {"rating": 2},
        {"rating": 3},
        {"rating": 4},
        {"rating": 5},
        {"rating": 1},
    ]

    assert get_priority_counts(records) == {
        "High": 3,
        "Medium": 1,
        "Low": 2,
    }


def test_priority_counts_skips_invalid_ratings():
    records = [
        {"rating": 1},
        {"rating": 3},
        {"rating": 5},
        {"rating": "bad"},
        {"rating": None},
    ]

    assert get_priority_counts(records) == {
        "High": 1,
        "Medium": 1,
        "Low": 1,
    }


def test_csv_export_uses_common_schema_and_priority():
    record = {
        "id": "1",
        "name": "A",
        "category": "Service",
        "rating": 2,
        "comment": "Needs attention",
        "date": "2026-11-29",
        "status": "New",
        "needs_attention": True,
        "legacy_field": "should not export",
    }

    rows = list(
        csv.DictReader(
            io.StringIO(export_feedback_csv([record]))
        )
    )

    assert rows[0]["id"] == "1"
    assert rows[0]["name"] == "A"
    assert rows[0]["Priority"] == "High"
    assert rows[0]["Sentiment"] == "Negative"
    assert rows[0]["Needs Attention"] == "True"

    assert "legacy_field" not in rows[0]

    assert list(rows[0].keys()) == [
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


def test_empty_csv_still_has_headers():
    result = export_feedback_csv([])

    header = next(
        csv.reader(io.StringIO(result))
    )

    assert header == [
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
