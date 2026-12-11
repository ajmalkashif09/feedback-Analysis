
"""Member 1 tests: Main application UI and page integration."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


APP_PATH = str(
    Path(__file__).resolve().parents[1] / "app.py"
)

PAGE_OPTIONS = [
    "⌂   Dashboard",
    "✎   Submit Feedback",
    "▤   Manage Feedback",
    "◷   Analytics",
    "⚑   Priority & Export",
]


def run_app():
    """Start the Streamlit application in the test environment."""
    return AppTest.from_file(APP_PATH, default_timeout=30).run()


def test_dashboard_loads_without_errors():
    """Dashboard should render successfully."""
    app = run_app()

    assert not app.exception


def test_sidebar_contains_all_five_pages():
    """Sidebar should provide all five application pages."""
    app = run_app()

    assert not app.exception
    assert len(app.radio) == 1

    assert list(app.radio[0].options) == PAGE_OPTIONS


@pytest.mark.parametrize(
    "page_option",
    PAGE_OPTIONS[1:],
    ids=[
        "submit-feedback",
        "manage-feedback",
        "analytics",
        "priority-export",
    ],
)
def test_navigation_pages_load_without_errors(page_option):
    """Every application page should load through sidebar navigation."""
    app = run_app()

    app.radio[0].set_value(page_option).run()

    assert not app.exception
    assert app.radio[0].value == page_option


def test_dashboard_displays_hero_and_rating_chart():
    """Dashboard should contain its main visual components."""
    app = run_app()

    assert not app.exception

    markdown_content = [
        element.value
        for element in app.markdown
    ]

    assert any(
        "FEEDBACK-LENS" in content
        for content in markdown_content
    )

    assert any(
        "Latest Customer Feedback" in content
        for content in markdown_content
    )

    assert any(
        "Rating Distribution" in content
        for content in markdown_content
    )


def test_submit_feedback_page_displays_form():
    """Submit Feedback page should display the customer form."""
    app = run_app()

    app.radio[0].set_value("✎   Submit Feedback").run()

    assert not app.exception

    assert any(
        element.value == "Submit Feedback"
        for element in app.title
    )

    assert any(
        element.value == "Tell us about your experience"
        for element in app.subheader
    )
