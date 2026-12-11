
import modules.storage as storage

from modules.management import (
    search_feedback,
    filter_feedback,
    update_feedback_status,
)
from modules.priorities import (
    get_priority,
    get_priority_counts,
    export_feedback_csv,
)


def test_complete_feedback_lifecycle(tmp_path, monkeypatch):
    # Use a temporary JSON file so the real feedback.json is untouched.
    data_file = tmp_path / "feedback.json"
    monkeypatch.setattr(storage, "FILE_PATH", data_file)

    # 1. Submit new feedback.
    new_id = storage.add_feedback({
        "name": "Test Customer",
        "category": "Delivery",
        "rating": 2,
        "comment": "Package arrived late",
    })

    assert new_id == "FB001"

    records = storage.load_feedback()

    assert len(records) == 1
    assert records[0]["status"] == "New"
    assert records[0]["needs_attention"] is False

    # 2. Search and filter feedback.
    assert search_feedback(records, "late")[0]["id"] == new_id
    assert filter_feedback(records, rating=2)[0]["id"] == new_id

    # 3. Check complaint priority.
    assert get_priority(records[0]["rating"]) == "High"
    assert get_priority_counts(records) == {
        "High": 1,
        "Medium": 0,
        "Low": 0,
    }

    # 4. Update workflow status.
    assert update_feedback_status(new_id, "Under Review") is True

    updated = storage.load_feedback()[0]
    assert updated["status"] == "Under Review"

    # 5. Flag feedback for attention.
    assert storage.set_needs_attention(new_id, True) is True

    updated = storage.load_feedback()[0]
    assert updated["needs_attention"] is True

    # 6. Confirm CSV export includes the new fields.
    csv_text = export_feedback_csv([updated])
    header = csv_text.splitlines()[0]

    assert "Priority" in header
    assert "Sentiment" in header
    assert "Needs Attention" in header
    assert "High" in csv_text

    # 7. Delete feedback.
    assert storage.delete_feedback(new_id) is True
    assert storage.load_feedback() == []


def test_storage_rejects_invalid_rating(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "FILE_PATH", tmp_path / "feedback.json")

    result = storage.add_feedback({
        "name": "A",
        "category": "Delivery",
        "rating": 6,
        "comment": "Bad",
    })

    assert result is False
