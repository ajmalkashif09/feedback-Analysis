# FEEDBACK-LENS: Member 1 Documentation

## Role: Frontend Development and User Interface

**Project:** FEEDBACK-LENS - Customer Feedback Analysis System  
**Module:** `app.py` and `modules/feedback_form.py`  
**Team Role:** Member 1

This document describes Member 1's contribution to the FEEDBACK-LENS project.

Member 1 is responsible for developing the frontend interface, integrating the different modules, managing application navigation, displaying the dashboard, and ensuring that the complete application works together.

## 1. Responsibilities

Member 1 is responsible for:

- Developing the main Streamlit application.
- Creating the application's user interface.
- Designing the sidebar and page navigation.
- Integrating the feedback submission form.
- Creating the main dashboard layout.
- Displaying dashboard metrics.
- Displaying the latest customer feedback.
- Integrating Member 2, Member 3, Member 4, and Member 5 modules.
- Performing application-level testing.
- Maintaining a consistent visual theme across the application.

## 2. Main Application

The main application is located at:

```text
app.py
```

It acts as the central entry point of FEEDBACK-LENS.

The application connects the different modules and allows users to navigate between the available pages.

The main navigation includes:

- Dashboard
- Submit Feedback
- Manage Feedback
- Analytics
- Priority & Export

## 3. Dashboard Interface

The dashboard provides an overview of customer feedback.

It displays five important metrics:

| Metric | Description |
|---|---|
| Total Feedback | Total number of submitted feedback records |
| Average Rating | Average customer rating |
| Under Review | Number of feedback records under review |
| Needs Attention | Number of records marked as needing attention |
| Resolved | Number of resolved feedback records |

The dashboard also displays:

- Latest customer feedback.
- Customer rating information.
- Feedback category and status.
- Rating distribution chart.

These elements help administrators understand the current feedback situation quickly.

## 4. Feedback Submission Interface

The feedback submission interface allows customers to submit their feedback through a Streamlit form.

The form collects:

- Customer name.
- Feedback category.
- Rating.
- Feedback comment.

After submission, the feedback is stored through Member 2's shared storage module.

The frontend handles the form interface and user interaction, while storage operations are handled separately.

## 5. Application Navigation

The sidebar provides navigation between the different sections of FEEDBACK-LENS.

The navigation connects the main application with the modules developed by the other team members.

| Page | Responsible Module |
|---|---|
| Dashboard | Member 1 |
| Submit Feedback | Member 1 and shared storage integration |
| Manage Feedback | Member 3 |
| Analytics | Member 4 |
| Priority & Export | Member 5 |

## 6. Module Integration

Member 1 integrates the individual modules into the main application.

The project uses the following modules:

| Module | Responsibility |
|---|---|
| `storage.py` | JSON storage and data handling |
| `feedback_form.py` | Feedback submission form |
| `management.py` | Feedback management and search |
| `analytics.py` | Analytics and business insights |
| `priorities.py` | Priority calculation and CSV export |
| `ui_helpers.py` | Reusable interface components |

The main application imports the required functions and passes feedback records to the respective pages.

## 7. Technologies Used

- **Python:** Main programming language used for application development.
- **Streamlit:** Used to build the frontend and application interface.
- **Plotly:** Used for interactive dashboard charts.
- **Git:** Used for version control.
- **GitHub:** Used for team collaboration and code integration.
- **VS Code:** Used as the development environment.

## 8. UI Design and Theme

The application uses a dark, minimal interface with restrained green accents.

The design focuses on:

- Clear navigation.
- Readable text.
- Consistent spacing.
- Organized dashboard cards.
- Easy-to-understand feedback information.
- Consistent styling across different pages.

The interface is designed to make feedback management simple and convenient.

## 9. Application-Level Testing

Member 1 is responsible for checking whether all integrated modules work correctly within the main application.

Application-level checks include:

- Starting the Streamlit application.
- Checking sidebar navigation.
- Submitting feedback through the form.
- Verifying that submitted feedback appears on the dashboard.
- Checking the feedback management page.
- Checking analytics visualizations.
- Checking priority classification.
- Checking CSV export.
- Checking empty states and error handling.

Individual module tests are maintained separately by the respective team members.

## 10. Running the Application

From the FEEDBACK-LENS repository root, run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The command starts the Streamlit application in the browser.

To check the main application syntax:

```powershell
.\.venv\Scripts\python.exe -m py_compile app.py
```

## 11. Project Structure

```text
FEEDBACK-LENS/
├── app.py
├── feedback.json
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── modules/
│   ├── __init__.py
│   ├── storage.py
│   ├── feedback_form.py
│   ├── management.py
│   ├── analytics.py
│   ├── priorities.py
│   └── ui_helpers.py
├── member_docs/
│   ├── member1_readme.md
│   ├── member2_readme.md
│   ├── member3_readme.md
│   ├── member4_readme.md
│   └── member5_readme.md
└── tests/
```

## 12. Viva Preparation

Member 1 should be able to explain:

1. What is Streamlit?
2. What is the purpose of `app.py`?
3. How does sidebar navigation work?
4. How are different modules integrated?
5. How does the feedback submission form work?
6. How are dashboard metrics displayed?
7. How does the application retrieve feedback records?
8. What is the role of Plotly in the dashboard?
9. How is the complete application tested?

## 13. Conclusion

Member 1's contribution connects the different components of FEEDBACK-LENS into one working application.

Through frontend development, dashboard design, navigation, module integration, and application-level testing, Member 1 helps provide a unified and user-friendly customer feedback management system.