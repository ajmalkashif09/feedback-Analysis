# FEEDBACK-LENS: Member 4 Documentation

## Role: Analytics and Business Insights

**Project:** FEEDBACK-LENS - Customer Feedback Analysis System  
**Module:** `modules/analytics.py`  
**Team Role:** Member 4

This document describes Member 4's contribution to the FEEDBACK-LENS project.

Member 4 is responsible for analyzing customer feedback and presenting useful information through dashboard metrics, charts, category analysis, and feedback trends.

The analytics module is integrated into the main Streamlit application. It is not a separate application.

## 1. Responsibilities

Member 4 is responsible for:

- Calculating dashboard metrics.
- Analyzing customer ratings.
- Displaying rating distribution charts.
- Calculating category-wise average ratings.
- Identifying categories that may need improvement.
- Analyzing feedback trends over time.
- Displaying interactive charts using Plotly.
- Handling empty feedback datasets.

## 2. Feedback Data Structure

The analytics module works with feedback records loaded through Member 2's shared storage module.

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

The `needs_attention` field is an additional Boolean field. It is independent of the feedback status.

Allowed status values:

- New
- Under Review
- Resolved

## 3. Dashboard Calculations

The analytics module calculates important information for the dashboard.

The dashboard metrics include:

| Metric | Description |
|---|---|
| Total Feedback | Total number of submitted feedback records |
| Average Rating | Average customer rating |
| Under Review | Number of feedback records under review |
| Needs Attention | Number of records marked as needing attention |
| Resolved | Number of resolved feedback records |

The module also calculates low-rated feedback and sentiment distribution.

These metrics help administrators understand the overall customer feedback situation.

## 4. Rating Analytics

Customer ratings range from 1 to 5.

The analytics module analyzes the distribution of ratings and presents the results through charts.

Rating analytics includes:

- Number of feedback records for each rating.
- Rating distribution visualization.
- Average customer rating.
- Category-wise average ratings.
- Sentiment distribution.

### Sentiment Calculation

Sentiment is calculated from the rating. It is not stored as a separate field in the JSON data.

| Rating | Sentiment |
|---|---|
| 1-2 stars | Negative |
| 3 stars | Neutral |
| 4-5 stars | Positive |

## 5. Category Weakness Analysis

Feedback records are grouped according to their categories.

The analytics module calculates category-level rating information to help identify areas where customers may be less satisfied.

This analysis helps administrators understand which service areas may require improvement.

Supported categories include:

- Product Quality
- Food Quality
- Customer Service
- Delivery
- Pricing
- Website/App

## 6. Feedback Trend Tracker

The trend tracker analyzes feedback using the submission date.

It helps administrators understand how feedback changes over time.

Trend analysis can help identify:

- Changes in feedback volume.
- Changes in customer ratings.
- Patterns in customer feedback over time.

The analytics implementation handles date information while preparing trend visualizations.

## 7. Technologies Used

- **Python:** Implements analytics calculations and data processing.
- **Streamlit:** Displays the analytics interface.
- **Plotly:** Creates interactive charts and visualizations.
- **Git and GitHub:** Support team collaboration and integration.

The current analytics implementation does not require Pandas.

## 8. Integration with the Main Application

The analytics module is located at:

```text
modules/analytics.py
```

The main application imports the analytics page:

```python
from modules.analytics import render_analytics_page
```

The main application loads feedback records through Member 2's storage module and passes them to the analytics page.

```python
records = load_feedback()
render_analytics_page(records)
```

The analytics module processes the records and displays the calculated metrics and visualizations.

## 9. Testing

Member 4's analytics tests are maintained in:

```text
tests/
├── test_analytics_member4.py
└── test_analytics_no_pandas.py
```

Run the Member 4 analytics tests from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests/test_analytics_member4.py
```

The tests check analytics calculations and related functionality.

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
    ├── test_analytics_member4.py
    └── test_analytics_no_pandas.py
```

## 11. Important Notes

- The analytics module uses the shared feedback records.
- It does not create another JSON storage file.
- It does not modify the shared storage structure.
- Sentiment is calculated from customer ratings.
- Analytics calculations are performed using Python.
- Plotly is used for interactive visualizations.
- Pandas is not required by the current analytics implementation.
- The module is integrated into the main Streamlit application.

## 12. Viva Preparation

Member 4 should be able to explain:

1. What dashboard metrics are calculated?
2. How is the average customer rating calculated?
3. How does rating distribution work?
4. How is sentiment derived from ratings?
5. Why is category-wise rating analysis useful?
6. How does the trend tracker use feedback dates?
7. Why is Plotly used for charts?
8. How does the analytics module receive feedback records from the main application?
9. Why does the current implementation not require Pandas?

## 13. Conclusion

Member 4's contribution converts customer feedback records into useful business insights.

Through dashboard calculations, rating analytics, category analysis, and feedback trend tracking, the analytics module helps administrators understand customer satisfaction and identify areas that may require improvement.

The module works as part of the integrated FEEDBACK-LENS application.