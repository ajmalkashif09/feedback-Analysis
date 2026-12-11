# FEEDBACK-LENS: Member 2 - JSON Storage and Data Handling

## Responsibility

Member 2 is responsible for storing, retrieving, validating, and managing customer feedback records using the project's shared JSON file.

The storage module does not build the Streamlit user interface.

## Main File

`modules/storage.py`

Data file: `feedback.json`

## Feedback Record Structure

Each feedback record contains seven standard fields:

| Field | Type | Description |
|---|---|---|
| `id` | String | Unique feedback ID, such as FB001 |
| `name` | String | Customer name |
| `category` | String | Feedback category |
| `rating` | Integer | Customer rating from 1 to 5 |
| `comment` | String | Customer feedback |
| `date` | String | Submission date in YYYY-MM-DD format |
| `status` | String | New, Under Review, or Resolved |

### Additional Field

The application also supports:

| Field | Type | Description |
|---|---|---|
| `needs_attention` | Boolean | Indicates whether feedback requires special attention |

This field is independent of the feedback status.

- `True`: Feedback is marked as needing attention.
- `False`: Feedback is not marked as needing attention.

Older records without this field are treated as `False`.

## Storage Functions

The storage module provides the following functions:

- `load_feedback()` - Loads feedback records from the JSON file.
- `save_feedback(feedback_list)` - Saves feedback records to JSON.
- `validate_feedback(feedback)` - Validates submitted feedback.
- `get_next_feedback_id(feedback_list)` - Generates the next feedback ID.
- `add_feedback(feedback)` - Adds a new feedback record.
- `update_feedback(feedback_id, updates)` - Updates permitted record fields.
- `set_needs_attention(feedback_id, needs_attention)` - Changes the attention flag.
- `delete_feedback(feedback_id)` - Deletes a feedback record.

## Function Responsibilities

| Function | Purpose |
|---|---|
| `load_feedback()` | Reads the shared feedback data |
| `save_feedback(feedback_list)` | Writes the feedback list to JSON |
| `validate_feedback(feedback)` | Checks submitted feedback |
| `get_next_feedback_id(feedback_list)` | Generates a unique ID |
| `add_feedback(feedback)` | Adds a new record with generated fields |
| `update_feedback(feedback_id, updates)` | Updates permitted fields |
| `set_needs_attention(feedback_id, needs_attention)` | Updates the attention flag |
| `delete_feedback(feedback_id)` | Removes a record by ID |

## Example Input from the Frontend

The frontend sends the customer-submitted fields:

```python
feedback = {
    "name": "Ajmal",
    "category": "Product Quality",
    "rating": 5,
    "comment": "Excellent product"
}
```

The storage module generates the additional record information, including the ID, date, and initial status.

## Example Saved JSON Record

```json
{
    "id": "FB001",
    "name": "Ajmal",
    "category": "Product Quality",
    "rating": 5,
    "comment": "Excellent product",
    "date": "2026-11-21",
    "status": "New",
    "needs_attention": false
}
```

## Integration with Other Members

- Member 1 uses the storage module to submit and retrieve feedback.
- Member 3 uses storage functions for feedback management, status updates, attention flags, and deletion.
- Member 4 receives feedback records for analytics.
- Member 5 receives feedback records for priority classification and CSV export.

Member 2 owns JSON reading and writing. Other modules should use the shared storage functions instead of creating separate JSON storage systems.

## Project Structure

```text
FEEDBACK-LENS/
│
├── feedback.json
│
├── modules/
│   ├── storage.py
│   ├── feedback_form.py
│   ├── management.py
│   ├── analytics.py
│   └── priorities.py
│
└── tests/
```

## Running Tests

From the project root:

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests/test_storage_member2.py
```

Tests should use temporary JSON files where appropriate so that the actual project feedback data is not accidentally overwritten.

## Learning Outcomes

- Python dictionaries and lists.
- JSON file handling.
- Reading and writing files.
- Data validation.
- Unique ID generation.
- Updating and deleting records.
- Working with shared data across modules.
- Unit testing.

---

**Project:** FEEDBACK-LENS  
**Role:** Member 2 - JSON Storage and Data Handling