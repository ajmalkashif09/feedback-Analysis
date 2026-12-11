# FEEDBACK-LENS

A beginner-friendly Customer Feedback Analysis System built using Python, Streamlit, JSON and Plotly.

FEEDBACK-LENS helps collect, manage and analyse customer feedback through a simple interactive dashboard. It identifies customer satisfaction patterns, highlights complaints and helps businesses understand areas that need improvement.

## Features

### 1. Feedback Submission
- Submit feedback using a simple form.
- Enter customer name, category, rating and comment.
- Validate required fields before submission.
- Save feedback records in JSON format.

### 2. Dashboard
- Display total feedback submissions.
- Show average customer rating.
- Track feedback status.
- Display feedback requiring attention.
- Show recent feedback records.

### 3. Feedback Management
- Search feedback records.
- Filter feedback using available criteria.
- Update feedback status.
- Mark or remove the Needs Attention flag.
- Delete feedback records.

### 4. Analytics
- Rating distribution and charts.
- Sentiment analysis based on ratings.
- Category-wise feedback analysis.
- Feedback trend tracking.

### 5. Priority and Export
- Automatically classify complaint priority.
- High priority: ratings 1–2.
- Medium priority: rating 3.
- Low priority: ratings 4–5.
- Export feedback data to CSV.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Application interface |
| JSON | Feedback data storage |
| Plotly | Interactive charts |
| Git | Version control |
| GitHub | Team collaboration and code hosting |
| VS Code | Development environment |
| Pytest | Automated testing |

## Data Format

Each feedback record contains these eight stored fields:

`id`, `name`, `category`, `rating`, `comment`, `date`, `status`, `needs_attention`

Priority and sentiment are calculated when required and are not stored as separate fields in the JSON record.

**Feedback categories:**
- Product Quality
- Food Quality
- Customer Service
- Delivery
- Pricing
- Website/App

**Feedback statuses:**
- New
- Under Review
- Resolved

## Project Structure

```text
FEEDBACK-LENS/
│
├── app.py
├── feedback.json
├── requirements.txt
├── README.md
│
├── modules/
│   ├── storage.py
│   ├── feedback_form.py
│   ├── management.py
│   ├── analytics.py
│   └── priorities.py
│
├── tests/
│   ├── test_storage.py
│   ├── test_management.py
│   ├── test_analytics.py
│   ├── test_priorities.py
│   └── ...
│
└── .streamlit/
    └── config.toml
```

## Team Contributions

| Member | Responsibility |
|---|---|
| Member 1 | Feedback submission form, frontend UI, application navigation and integration |
| Member 2 (Ajmal) | JSON storage and data handling |
| Member 3 (Alam) | Feedback management, search, filters and status updates |
| Member 4 (Juilee) | Analytics, calculations and charts |
| Member 5 (Ravi) | Complaint priority classification and CSV export |

## Installation and Setup

### Requirements
- Python 3.12
- VS Code
- Git

### Setup on Windows (PowerShell)

Open PowerShell in the project folder and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If virtual environment activation is blocked, use:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the Application

```powershell
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

`http://localhost:8501`

## Run Automated Tests

Run the complete test suite:

```powershell
python -m pytest -q
```

For detailed results:

```powershell
python -m pytest -v
```

For skipped-test explanations:

```powershell
python -m pytest -q -rs
```

**Latest verified test result:**
- 125 tests passed.
- 2 tests skipped.
- 0 tests failed.

The two skipped analytics tests require the optional `sample_feedback_corrected.json` test data file, which was not present during the test run.

## Important Notes

- Keep `feedback.json` in the project root. It contains the application's feedback data.
- Do not overwrite or replace live feedback data with test fixtures.
- Test fixtures are separate from the live feedback file.
- The project does not require API keys or external AI services.
- Pandas is not required by the current application.
- The application uses Python calculations and Plotly for analytics and visualisation.
- Do not include `.venv`, `__pycache__` or `.pyc` files in GitHub.
