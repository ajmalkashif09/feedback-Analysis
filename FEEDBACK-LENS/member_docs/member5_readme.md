# FEEDBACK-LENS: Member 5 Documentation

## Role: Priority Management and CSV Export

**Project:** FEEDBACK-LENS - Customer Feedback Analysis System  
**Module:** `modules/priorities.py`  
**Team Role:** Member 5

This document describes Member 5's contribution to the FEEDBACK-LENS Customer Feedback Analysis System.

Member 5 is responsible for calculating feedback priorities, displaying feedback according to priority levels, calculating priority counts, and providing CSV export functionality.

The priority module is integrated into the main Streamlit application. It is not a separate application.

## 1. Responsibilities

Member 5 is responsible for:

- Calculating feedback priority from customer ratings.
- Categorizing feedback into High, Medium, and Low priority.
- Calculating the number of records in each priority category.
- Displaying feedback in separate priority sections.
- Generating CSV data for export.
- Handling empty feedback lists.
- Integrating the priority page into the main application.

## 2. Common Feedback Record Schema

The module works with feedback records maintained by Member 2's shared storage module.

The standard feedback fields are:

| Field | Description |
|---|---|
| `id` | Unique feedback ID |
| `name` | Customer name |
| `category` | Feedback category |
| `rating` | Customer rating from 1 to 5 |
| `comment` | Customer feedback message |
| `date` | Date of feedback submission |
| `status` | Current feedback status |
| `needs_attention` | Boolean flag indicating whether feedback needs attention |

Priority is calculated from the rating. It is not stored as a separate field in the original JSON record.

## 3. Priority Mapping

The system calculates priority using the following rules:

| Rating | Priority |
|---|---|
| 1-2 | High |
| 3 | Medium |
| 4-5 | Low |

### Explanation

- **High Priority:** Feedback with ratings of 1 or 2 indicates a poor customer experience and requires attention.
- **Medium Priority:** Feedback with a rating of 3 indicates an average experience.
- **Low Priority:** Feedback with ratings of 4 or 5 indicates a positive customer experience.

## 4. Priority Counts

The module calculates the number of feedback records belonging to each priority category.

It provides counts for:

- High Priority
- Medium Priority
- Low Priority

These counts help administrators understand how many feedback records fall into each category.

## 5. Priority Management Interface

The Streamlit priority page displays feedback in separate sections:

- High Priority Feedback
- Medium Priority Feedback
- Low Priority Feedback

This makes it easier for administrators to identify and review feedback based on its calculated priority.

The page uses the shared table-rendering helper from `modules/ui_helpers.py`.

## 6. CSV Export

The module provides CSV export functionality.

CSV stands for Comma-Separated Values. It is a common file format used to store tabular data.

The exported data contains the feedback information along with an additional calculated `Priority` column.

Priority is calculated during processing and is not permanently added to the original JSON records.

The module also supports generating a header-only CSV when the feedback list is empty.

### CSV Export Function

```python
from modules.priorities import export_feedback_csv

csv_text = export_feedback_csv(records)
```

The generated CSV text can be used by the Streamlit application to provide a download option.

## 7. Integration with the Main Application

The priority module is located at:

```text
modules/priorities.py
```

The main application loads feedback records through Member 2's storage module and passes them to Member 5's priority page.

```python
from modules.priorities import render_priority_page

records = load_feedback()
render_priority_page(records)
```

The priority module does not independently load or save `feedback.json`.

Member 2 owns the shared storage system, while the main application handles navigation and page integration.

## 8. Technologies Used

- **Python:** Implements priority calculations and CSV generation.
- **Streamlit:** Displays the priority management interface.
- **CSV and IO:** Python built-in modules used for CSV generation.
- **Git and GitHub:** Support team collaboration and integration.

The current priority implementation does not require Pandas.

## 9. Testing

Member 5's tests are maintained in:

```text
tests/
└── test_priorities_member5.py
```

Run the tests from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests/test_priorities_member5.py
```

The tests cover priority mapping, priority counts, CSV generation, and empty export handling.

These are module-level tests. They do not independently verify the complete Streamlit application.

## 10. Project Structure

```text
FEEDBACK-LENS/
├── app.py
├── feedback.json
├── requirements.txt
├── modules/
│   ├── storage.py
│   ├── feedback_form.py
│   ├── management.py
│   ├── analytics.py
│   ├── priorities.py
│   └── ui_helpers.py
└── tests/
    └── test_priorities_member5.py
```

## 11. Important Notes

- Priority is calculated from the customer rating.
- Priority is not stored in the original JSON record.
- The original feedback records are managed by Member 2's storage module.
- The priority page is integrated into the main Streamlit application.
- CSV export provides an additional calculated Priority column.
- The current implementation does not require Pandas.
- The module does not replace the main `app.py`.

## 12. Viva Preparation

Member 5 should be able to explain:

1. What is feedback priority?
2. How is priority calculated from ratings?
3. Why are ratings 1-2 classified as High Priority?
4. What is the difference between High, Medium, and Low priority?
5. How are priority counts calculated?
6. What is CSV and why is it useful?
7. Why is Priority calculated instead of stored in JSON?
8. How does the priority module integrate with the main application?

## 13. Conclusion

Member 5's contribution helps administrators identify feedback that requires attention and organize customer feedback according to priority.

The priority calculation and CSV export features make the FEEDBACK-LENS application more useful for reviewing customer feedback and understanding customer satisfaction.