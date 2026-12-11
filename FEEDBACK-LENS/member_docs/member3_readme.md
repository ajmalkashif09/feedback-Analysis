# FEEDBACK-LENS: Member 3 Documentation

## Role: Feedback Management and Search & Filters

This document describes Member 3's contribution to the FEEDBACK-LENS Customer Feedback Analysis System.

Member 3 is responsible for managing submitted feedback records, helping administrators search and filter feedback, update feedback status, mark records that need attention, and delete records when required.

This module is integrated into the main Streamlit application. It is not a separate application.

## 1. Responsibilities

Member 3 is responsible for:

- Displaying submitted feedback records.
- Searching feedback by ID, customer name, category, and comment.
- Filtering feedback by rating, category, and status.
- Updating feedback status.
- Marking or unmarking feedback as needing attention.
- Deleting feedback records.
- Handling empty search results and feedback lists.

## 2. Feedback Data Structure

The management module works with the shared feedback records maintained by Member 2.

Each feedback record contains these fields:

| Field | Description |
|---|---|
| `id` | Unique feedback ID |
| `name` | Customer name |
| `category` | Feedback category |
| `rating` | Customer rating from 1 to 5 |
| `comment` | Customer feedback message |
| `date` | Date of submission |
| `status` | Current feedback status |
| `needs_attention` | Boolean flag indicating whether the feedback needs attention |

The `needs_attention` field is independent of the feedback status. Older records without this field are treated as not needing attention.

### Allowed status values

- New
- Under Review
- Resolved

## 3. Search and Filters

The management page provides the following search and filtering features:

**Search:** Administrators can search using:
- Feedback ID
- Customer name
- Category
- Feedback comment

**Filters:** Administrators can narrow down records using:
- Rating
- Category
- Status

These features make it easier to locate specific feedback records.

## 4. Feedback Management

Administrators can perform the following actions:

### Update Status
Change a feedback record's status to New, Under Review, or Resolved.

### Needs Attention
Mark a feedback record as needing attention or remove that flag when it is no longer required.

### Delete Feedback
Delete a feedback record through the management interface.

**Note:** The current application does not provide an interface to edit the customer's name, category, rating, or comment.

## 5. Storage Ownership and Integration

Member 2 owns the shared JSON storage system and `feedback.json`.

Member 3 does not create another storage file or directly read and write JSON data.

The management module uses the shared functions from Member 2's `modules/storage.py`:

```python
from .storage import (
    load_feedback,
    update_feedback,
    delete_feedback,
    set_needs_attention
)
```

The management module uses these functions to update status, change the attention flag, and delete records.

## 6. Main Application Integration

The main application loads feedback records and passes them to the management page.

```python
from modules.storage import load_feedback
from modules.management import render_management_page

records = load_feedback()
render_management_page(records)
```

After a successful update or deletion, the application refreshes so the latest records can be displayed.

## 7. Testing

Member 3's tests are maintained in:

```text
tests/
└── test_management_member3.py
```

The tests cover management functionality such as:

- Searching feedback.
- Filtering feedback.
- Updating feedback status.
- Managing the Needs Attention flag.
- Deleting feedback.
- Handling empty feedback lists.

Run the tests from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests/test_management_member3.py
```

These are module-level tests. They do not independently verify the complete application or the real JSON persistence layer.

## 8. Technologies Used

- **Python:** Implements management and filtering logic.
- **Streamlit:** Creates the feedback management interface.
- **JSON:** Stores feedback through Member 2's shared storage module.
- **Git and GitHub:** Support collaboration and integration.

## 9. Project Structure

```text
FEEDBACK-LENS/
├── app.py
├── feedback.json
├── modules/
│   ├── storage.py
│   ├── management.py
│   ├── feedback_form.py
│   ├── analytics.py
│   └── priorities.py
└── tests/
    └── test_management_member3.py
```

## 10. Conclusion

Member 3's contribution makes it easier for administrators to organize, locate, monitor, and manage customer feedback.

The management module works with Member 2's shared storage functions and is integrated into the main FEEDBACK-LENS Streamlit application.