
"""Complaint priority classification and CSV export for FEEDBACK-LENS."""

import csv
import io
from collections import Counter
from typing import Any, Iterable, Mapping

from modules.ui_helpers import render_html_table
from modules.analytics import calculate_sentiment_from_rating


COMMON_FIELDS = (
    "id",
    "name",
    "category",
    "rating",
    "comment",
    "date",
    "status",
)

PRIORITY_ORDER = ("High", "Medium", "Low")


def get_priority(rating: int) -> str:
    """Classify feedback priority based on its rating."""

    rating = int(rating)

    if rating in (1, 2):
        return "High"

    if rating == 3:
        return "Medium"

    if rating in (4, 5):
        return "Low"

    raise ValueError("Rating must be an integer from 1 to 5.")


def get_priority_counts(
    records: Iterable[Mapping[str, Any]]
) -> dict[str, int]:
    """Count feedback records in each priority group."""

    counts = Counter({
        priority: 0 for priority in PRIORITY_ORDER
    })

    for record in records:
        try:
            priority = get_priority(record.get("rating"))
            counts[priority] += 1
        except (TypeError, ValueError):
            continue

    return dict(counts)


def export_feedback_csv(
    records: Iterable[Mapping[str, Any]]
) -> str:
    """Generate CSV content with priority, sentiment and attention status."""

    output = io.StringIO(newline="")

    fields = [
        *COMMON_FIELDS,
        "Priority",
        "Sentiment",
        "Needs Attention",
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fields,
        extrasaction="ignore",
    )

    writer.writeheader()

    for record in records:

        row = {
            field: record.get(field, "")
            for field in COMMON_FIELDS
        }

        try:
            rating = record.get("rating")

            row["Priority"] = get_priority(rating)
            row["Sentiment"] = calculate_sentiment_from_rating(rating)

        except (TypeError, ValueError):
            row["Priority"] = ""
            row["Sentiment"] = ""

        row["Needs Attention"] = record.get(
            "needs_attention",
            False,
        )

        writer.writerow(row)

    return output.getvalue()


def render_priority_page(
    records: Iterable[Mapping[str, Any]]
) -> None:
    """Display separate High, Medium, and Low priority tables."""

    import streamlit as st

    records = list(records)

    st.title("Complaint Priority")

    counts = get_priority_counts(records)

    col1, col2, col3 = st.columns(3)

    col1.metric("High Priority", counts["High"])
    col2.metric("Medium Priority", counts["Medium"])
    col3.metric("Low Priority", counts["Low"])

    categorized = {
        priority: []
        for priority in PRIORITY_ORDER
    }

    for record in records:

        try:
            priority = get_priority(
                record.get("rating")
            )
        except (TypeError, ValueError):
            continue

        row = {
            field: record.get(field, "")
            for field in COMMON_FIELDS
        }

        row["Priority"] = priority

        categorized[priority].append(row)

    st.divider()

    # High priority complaints
    st.subheader("High Priority Complaints")

    if categorized["High"]:
        render_html_table(
            categorized["High"],
            compact=True,
        )
    else:
        st.info("No high-priority complaints.")

    st.divider()

    # Medium priority feedback
    st.subheader("Medium Priority Feedback")

    if categorized["Medium"]:
        render_html_table(
            categorized["Medium"],
            compact=True,
        )
    else:
        st.info("No medium-priority feedback.")

    st.divider()

    # Low priority feedback
    st.subheader("Low Priority Feedback")

    if categorized["Low"]:
        render_html_table(
            categorized["Low"],
            compact=True,
        )
    else:
        st.info("No low-priority feedback.")

    st.divider()

    st.download_button(
        label="Download Feedback CSV",
        data=export_feedback_csv(records).encode("utf-8-sig"),
        file_name="customer_feedback.csv",
        mime="text/csv",
        use_container_width=True,
    )
