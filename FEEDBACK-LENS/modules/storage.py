
import json
from datetime import date
from pathlib import Path

# JSON file location
FILE_PATH = Path(__file__).resolve().parent.parent / "feedback.json"

VALID_STATUSES = {"New", "Under Review", "Resolved"}
EDITABLE_FIELDS = {"name", "category", "rating", "comment", "status"}


def load_feedback():
    """Load feedback records. Return an empty list for missing/invalid JSON."""
    if not FILE_PATH.exists():
        return []

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            feedback = json.load(file)

        return feedback if isinstance(feedback, list) else []
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        return []


def save_feedback(feedback_list):
    """Save a list of feedback records to the JSON file."""
    if not isinstance(feedback_list, list):
        return False

    try:
        with open(FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(feedback_list, file, indent=4, ensure_ascii=False)
        return True
    except OSError:
        return False


def validate_feedback(feedback):
    """Validate the fields supplied by the feedback form."""
    if not isinstance(feedback, dict):
        return False

    if not isinstance(feedback.get("name"), str) or not feedback["name"].strip():
        return False

    if not isinstance(feedback.get("category"), str) or not feedback["category"].strip():
        return False

    if type(feedback.get("rating")) is not int or not 1 <= feedback["rating"] <= 5:
        return False

    if not isinstance(feedback.get("comment"), str) or not feedback["comment"].strip():
        return False

    return True


def get_next_feedback_id(feedback_list):
    """Generate the next ID in FB001, FB002, ... format."""
    numbers = []

    for item in feedback_list:
        if isinstance(item, dict):
            value = item.get("id")
            if isinstance(value, str) and value.startswith("FB") and value[2:].isdigit():
                numbers.append(int(value[2:]))

    return f"FB{max(numbers, default=0) + 1:03d}"


def add_feedback(feedback):
    """Add feedback with automatically generated ID, date, status and attention flag."""
    if not validate_feedback(feedback):
        return False

    feedback_list = load_feedback()

    new_feedback = {
        "id": get_next_feedback_id(feedback_list),
        "name": feedback["name"].strip(),
        "category": feedback["category"].strip(),
        "rating": feedback["rating"],
        "comment": feedback["comment"].strip(),
        "date": date.today().isoformat(),
        "status": "New",
        "needs_attention": False,
    }

    if not save_feedback(feedback_list + [new_feedback]):
        return False

    return new_feedback["id"]


def update_feedback(feedback_id, updates):
    """Update allowed fields of an existing record."""
    if not isinstance(updates, dict) or not updates:
        return False

    if not set(updates).issubset(EDITABLE_FIELDS):
        return False

    feedback_list = load_feedback()

    for item in feedback_list:
        if isinstance(item, dict) and item.get("id") == feedback_id:
            updated = item.copy()
            updated.update(updates)

            if not validate_feedback(updated):
                return False

            if updated.get("status") not in VALID_STATUSES:
                return False

            item.update(updates)
            return save_feedback(feedback_list)

    return False


def set_needs_attention(feedback_id, needs_attention):
    """Set or remove the Needs Attention flag for a feedback record."""
    if not isinstance(feedback_id, str) or not feedback_id:
        return False

    if type(needs_attention) is not bool:
        return False

    feedback_list = load_feedback()

    for item in feedback_list:
        if isinstance(item, dict) and item.get("id") == feedback_id:
            item["needs_attention"] = needs_attention
            return save_feedback(feedback_list)

    return False


def delete_feedback(feedback_id):
    """Delete a record by its string ID."""
    feedback_list = load_feedback()

    new_list = [
        item for item in feedback_list
        if not isinstance(item, dict) or item.get("id") != feedback_id
    ]

    if len(new_list) == len(feedback_list):
        return False

    return save_feedback(new_list)
def is_needs_attention(feedback):
    """Return whether a feedback record needs attention."""
    if not isinstance(feedback, dict):
        return False

    return feedback.get("needs_attention", False) is True