
"""FEEDBACK-LENS analytics using standard Python and Plotly."""

from collections import defaultdict
from datetime import datetime
from typing import List, Dict, Tuple
import re

import plotly.graph_objects as go

from modules.ui_helpers import render_html_table


# --------------------------------------------------
# FEEDBACK-LENS CHARCOAL AND FOREST PALETTE
# --------------------------------------------------

DARK = "#101817"
LIGHT = "#DAF1DE"
SAGE = "#8EB69B"
FOREST = "#235347"
MUTED = "#A8BDB0"
SURFACE = "#191F1D"

CHART_COLORS = [
    "#235347",
    "#326957",
    "#4F8B70",
    "#8EB69B",
    "#DAF1DE",
]


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

def _valid_rating(value):
    return type(value) is int and 1 <= value <= 5


def validate_feedback_data(records: List[Dict]) -> Tuple[bool, str]:
    if not records:
        return False, "No feedback records found."

    required = [
        "id", "name", "category", "rating",
        "comment", "date", "status"
    ]

    valid_statuses = {"New", "Under Review", "Resolved"}

    for idx, record in enumerate(records):

        if not isinstance(record, dict):
            return False, f"Record {idx}: Must be an object."

        for field in required:
            if field not in record:
                return False, f"Record {idx}: Missing required field '{field}'"

            if field in ("id", "name", "category", "comment"):
                if not isinstance(record[field], str) or not record[field].strip():
                    return False, f"Record {idx}: Field '{field}' is empty"

        if not _valid_rating(record["rating"]):
            if type(record["rating"]) is not int:
                return False, f"Record {idx}: Rating must be an integer"
            return False, f"Record {idx}: Rating must be 1-5"

        if record["status"] not in valid_statuses:
            return False, f"Record {idx}: Invalid status '{record['status']}'"

        date_str = str(record["date"]).strip()

        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
            return False, f"Record {idx}: Date must follow YYYY-MM-DD format"

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return False, f"Record {idx}: Invalid date value '{date_str}'"

        if "needs_attention" in record and type(record["needs_attention"]) is not bool:
            return False, f"Record {idx}: needs_attention must be True or False"

    return True, "Data validation passed."


# --------------------------------------------------
# DASHBOARD CALCULATIONS
# --------------------------------------------------

def calculate_total_feedback(records: List[Dict]) -> int:
    return len(records or [])


def calculate_average_rating(records: List[Dict]) -> float:
    ratings = [
        record.get("rating")
        for record in (records or [])
        if isinstance(record, dict) and _valid_rating(record.get("rating"))
    ]

    return round(sum(ratings) / len(ratings), 2) if ratings else 0.0


def calculate_low_rated_feedback(records: List[Dict]) -> int:
    return sum(
        1
        for record in (records or [])
        if isinstance(record, dict)
        and _valid_rating(record.get("rating"))
        and record["rating"] <= 2
    )


def calculate_under_review_feedback(records: List[Dict]) -> int:
    return sum(
        1
        for record in (records or [])
        if isinstance(record, dict)
        and record.get("status") == "Under Review"
    )


def calculate_needs_attention_feedback(records: List[Dict]) -> int:
    return sum(
        1
        for record in (records or [])
        if isinstance(record, dict)
        and record.get("needs_attention", False) is True
    )


def calculate_sentiment_from_rating(rating: int) -> str:
    if rating <= 2:
        return "Negative"
    if rating == 3:
        return "Neutral"
    return "Positive"


def calculate_sentiment_counts(records: List[Dict]) -> Dict[str, int]:
    counts = {
        "Positive": 0,
        "Neutral": 0,
        "Negative": 0,
    }

    for record in (records or []):
        if isinstance(record, dict) and _valid_rating(record.get("rating")):
            sentiment = calculate_sentiment_from_rating(record["rating"])
            counts[sentiment] += 1

    return counts


def get_dashboard_metrics(records: List[Dict]) -> Dict:
    return {
        "total_feedback": calculate_total_feedback(records),
        "average_rating": calculate_average_rating(records),
        "low_rated_feedback": calculate_low_rated_feedback(records),
        "under_review_feedback": calculate_under_review_feedback(records),
        "needs_attention_feedback": calculate_needs_attention_feedback(records),
        "sentiment_counts": calculate_sentiment_counts(records),
    }


# --------------------------------------------------
# RATING AND CATEGORY ANALYSIS
# --------------------------------------------------

def calculate_rating_distribution(records: List[Dict]) -> Dict[int, int]:
    counts = {rating: 0 for rating in range(1, 6)}

    for record in (records or []):
        if isinstance(record, dict) and _valid_rating(record.get("rating")):
            counts[record["rating"]] += 1

    return counts


def calculate_category_averages(records: List[Dict]) -> Dict[str, float]:
    grouped = defaultdict(list)

    for record in (records or []):
        if (
            isinstance(record, dict)
            and isinstance(record.get("category"), str)
            and _valid_rating(record.get("rating"))
        ):
            grouped[record["category"]].append(record["rating"])

    return {
        category: round(sum(values) / len(values), 2)
        for category, values in grouped.items()
    }


# --------------------------------------------------
# COMMON CHART LAYOUT
# --------------------------------------------------

def _chart_layout(fig, title, height=420):
    """Apply the common minimal FEEDBACK-LENS chart layout."""

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=19, color=LIGHT),
        ),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(
            color=LIGHT,
            family="Inter, Segoe UI, Arial, sans-serif",
        ),
        height=height,
        margin=dict(l=35, r=25, t=65, b=45),
        legend=dict(
            font=dict(color=MUTED),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor="#26332D",
            bordercolor=FOREST,
            font_color=LIGHT,
        ),
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        color=MUTED,
        linecolor="#35443B",
    )

    fig.update_yaxes(
        gridcolor="rgba(142,182,155,0.14)",
        zeroline=False,
        color=MUTED,
        linecolor="#35443B",
    )

    return fig


# --------------------------------------------------
# RATING DISTRIBUTION CHART
# --------------------------------------------------

def create_rating_distribution_chart(records: List[Dict]):
    counts = calculate_rating_distribution(records)

    if not records:
        return None

    fig = go.Figure(
        go.Bar(
            x=[f"{rating} Star" for rating in counts],
            y=list(counts.values()),
            marker_color=CHART_COLORS,
            marker_line_width=0,
            hovertemplate="%{x}<br>Feedback: %{y}<extra></extra>",
        )
    )

    fig.update_layout(
        xaxis_title="Rating",
        yaxis_title="Number of Feedback Records",
        bargap=0.25,
    )

    return _chart_layout(fig, "Rating Distribution")


# --------------------------------------------------
# CATEGORY AVERAGE CHART
# --------------------------------------------------

def create_category_average_chart(records: List[Dict]):
    averages = calculate_category_averages(records)

    if not averages:
        return None

    items = sorted(
        averages.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    fig = go.Figure(
        go.Bar(
            x=[item[0] for item in items],
            y=[item[1] for item in items],
            marker_color=SAGE,
            marker_line_width=0,
            hovertemplate="%{x}<br>Average: %{y}/5<extra></extra>",
        )
    )

    fig.update_layout(
        xaxis_title="Category",
        yaxis_title="Average Rating",
        yaxis_range=[0, 5],
        bargap=0.3,
    )

    return _chart_layout(fig, "Average Rating by Category")


# --------------------------------------------------
# SENTIMENT DISTRIBUTION
# --------------------------------------------------

def create_sentiment_distribution_chart(records: List[Dict]):
    counts = calculate_sentiment_counts(records)

    if not any(counts.values()):
        return None

    fig = go.Figure(
        go.Pie(
            labels=list(counts.keys()),
            values=list(counts.values()),
            hole=0.55,
            marker=dict(
                colors=[
                    "#8EB69B",
                    "#4F8B70",
                    "#235347",
                ],
                line=dict(color=SURFACE, width=3),
            ),
            textinfo="label+percent",
            textfont=dict(color=LIGHT),
        )
    )

    return _chart_layout(fig, "Customer Sentiment")


# --------------------------------------------------
# CATEGORY WEAKNESS DETECTION
# --------------------------------------------------

def detect_weakest_category(records: List[Dict]) -> Dict:
    averages = calculate_category_averages(records)

    if not averages:
        return {
            "category": "No data",
            "average_rating": 0.0,
            "reason": "No feedback records available for analysis.",
            "has_data": False,
        }

    weakest = min(averages, key=averages.get)

    matching = [
        record
        for record in records
        if isinstance(record, dict)
        and record.get("category") == weakest
        and _valid_rating(record.get("rating"))
    ]

    low_count = sum(
        1 for record in matching if record["rating"] <= 2
    )

    average = averages[weakest]
    count = len(matching)

    if average < 2:
        reason = (
            f"Critical issue: {weakest} has an average rating "
            f"of {average}/5. Out of {count} records, {low_count} "
            "are low-rated (1-2 stars). Immediate improvement action required."
        )
    elif average < 3:
        reason = (
            f"Needs improvement: {weakest} has an average rating "
            f"of {average}/5. With {low_count} low-rated feedback "
            f"out of {count} records, customer satisfaction is below acceptable levels."
        )
    else:
        reason = (
            f"{weakest} has the lowest average rating at {average}/5. "
            f"While not critical, there are {low_count} low-rated responses. "
            "Consider targeted improvements."
        )

    return {
        "category": weakest,
        "average_rating": average,
        "feedback_count": count,
        "low_rated_count": low_count,
        "reason": reason,
        "has_data": True,
    }


def get_category_comparison(records: List[Dict]) -> List[Dict]:
    averages = calculate_category_averages(records)
    rows = []

    for category, average in averages.items():

        matching = [
            record
            for record in records
            if isinstance(record, dict)
            and record.get("category") == category
            and _valid_rating(record.get("rating"))
        ]

        rows.append({
            "Category": category,
            "Average Rating": average,
            "Total Records": len(matching),
            "Low-Rated (1-2 Stars)": sum(
                1 for record in matching if record["rating"] <= 2
            ),
        })

    return sorted(
        rows,
        key=lambda row: row["Average Rating"],
        reverse=True,
    )


# --------------------------------------------------
# DATE-BASED TREND CALCULATIONS
# --------------------------------------------------

def calculate_date_based_trends(records: List[Dict]) -> Dict:
    grouped = defaultdict(list)

    for record in (records or []):

        if (
            not isinstance(record, dict)
            or "date" not in record
            or not _valid_rating(record.get("rating"))
        ):
            continue

        try:
            parsed = datetime.strptime(
                str(record.get("date", "")).strip(),
                "%Y-%m-%d",
            ).date()
        except (TypeError, ValueError):
            continue

        grouped[parsed.isoformat()].append(record["rating"])

    dates = sorted(grouped)

    volumes = [len(grouped[day]) for day in dates]

    averages = [
        round(sum(grouped[day]) / len(grouped[day]), 2)
        for day in dates
    ]

    rows = [
        {
            "date": day,
            "volume": volume,
            "average_rating": average,
        }
        for day, volume, average in zip(dates, volumes, averages)
    ]

    return {
        "dates": dates,
        "daily_volume": volumes,
        "daily_average_rating": averages,
        "dataframe": rows,
        "has_data": bool(dates),
    }


# --------------------------------------------------
# FEEDBACK VOLUME TREND CHART
# --------------------------------------------------

def create_feedback_volume_trend_chart(records: List[Dict]):
    trends = calculate_date_based_trends(records)

    if not trends["has_data"]:
        return None

    fig = go.Figure(
        go.Scatter(
            x=trends["dates"],
            y=trends["daily_volume"],
            mode="lines+markers",
            line=dict(color=SAGE, width=3),
            marker=dict(
                size=8,
                color=LIGHT,
                line=dict(color=FOREST, width=1),
            ),
            fill="tozeroy",
            fillcolor="rgba(142,182,155,0.10)",
            hovertemplate="Date: %{x}<br>Feedback: %{y}<extra></extra>",
        )
    )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Feedback Count",
    )

    return _chart_layout(fig, "Feedback Volume Over Time")


# --------------------------------------------------
# AVERAGE RATING TREND CHART
# --------------------------------------------------

def create_average_rating_trend_chart(records: List[Dict]):
    trends = calculate_date_based_trends(records)

    if not trends["has_data"]:
        return None

    fig = go.Figure(
        go.Scatter(
            x=trends["dates"],
            y=trends["daily_average_rating"],
            mode="lines+markers",
            line=dict(color="#8EB69B", width=3),
            marker=dict(
                size=8,
                color="#DAF1DE",
                line=dict(color="#235347", width=1),
            ),
            fill="tozeroy",
            fillcolor="rgba(142,182,155,0.10)",
            hovertemplate="Date: %{x}<br>Average: %{y}/5<extra></extra>",
        )
    )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Average Rating",
        yaxis_range=[0, 5],
    )

    return _chart_layout(fig, "Average Rating Trend Over Time")


# --------------------------------------------------
# TREND ANALYSIS
# --------------------------------------------------

def analyze_trends(records: List[Dict]) -> Dict:
    trends = calculate_date_based_trends(records)
    ratings = trends["daily_average_rating"]

    if not trends["has_data"] or len(ratings) < 2:
        return {
            "trend_direction": "insufficient_data",
            "trend_observation": "Not enough data to analyze trends.",
        }

    third = max(1, len(ratings) // 3)

    first_average = sum(ratings[:third]) / len(ratings[:third])
    last_average = sum(ratings[-third:]) / len(ratings[-third:])

    difference = last_average - first_average

    if difference > 0.3:
        direction = "improving"
        observation = (
            "Customer satisfaction is improving! Average rating "
            f"increased by {abs(difference):.2f} points."
        )

    elif difference < -0.3:
        direction = "declining"
        observation = (
            "Concern: Customer satisfaction is declining. Average rating "
            f"decreased by {abs(difference):.2f} points."
        )

    else:
        direction = "stable"
        observation = (
            "Customer satisfaction is relatively stable "
            f"(variation: {abs(difference):.2f} points)."
        )

    return {
        "trend_direction": direction,
        "trend_observation": observation,
        "first_period_avg": round(first_average, 2),
        "last_period_avg": round(last_average, 2),
        "change": round(difference, 2),
    }


# --------------------------------------------------
# ANALYTICS PAGE
# --------------------------------------------------

def render_analytics_page(records: List[Dict]):
    import streamlit as st

    st.title("Analytics")

    if not records:
        st.info("No feedback records yet. Submit feedback to view analytics.")
        return

    metrics = get_dashboard_metrics(records)

    st.subheader("Analytics Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Feedback", metrics["total_feedback"])
    col2.metric("Average Rating", f'{metrics["average_rating"]}/5')
    col3.metric("Under Review", metrics["under_review_feedback"])
    col4.metric("Needs Attention", metrics["needs_attention_feedback"])

    st.divider()

    st.subheader("Rating Analytics")

    left, right = st.columns(2)

    with left:
        chart = create_rating_distribution_chart(records)

        if chart is not None:
            st.plotly_chart(chart, use_container_width=True)

    with right:
        chart = create_category_average_chart(records)

        if chart is not None:
            st.plotly_chart(chart, use_container_width=True)

    chart = create_sentiment_distribution_chart(records)

    if chart is not None:
        st.plotly_chart(chart, use_container_width=True)

    st.divider()

    st.subheader("Category Weakness Analysis")

    weakest = detect_weakest_category(records)

    if weakest["has_data"]:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Weakest Category",
            weakest["category"],
            f'{weakest["average_rating"]}/5',
        )

        col2.metric("Total Records", weakest["feedback_count"])

        col3.metric("Low-Rated (1-2 Stars)", weakest["low_rated_count"])

        st.write("**Category Comparison**")

        rows = get_category_comparison(records)

        render_html_table(rows, compact=True)

    else:
        st.info("Not enough data for category analysis.")

    st.divider()

    st.subheader("Feedback Trend Tracker")

    trend = analyze_trends(records)

    if trend["trend_direction"] == "insufficient_data":
        st.info(
            "Not enough daily data for trend analysis. "
            "At least two different dates are required."
        )
        return

    st.write("**Trend:** " + trend["trend_observation"])

    col1, col2, col3 = st.columns(3)

    col1.metric("First Period Average", f'{trend["first_period_avg"]}/5')
    col2.metric("Last Period Average", f'{trend["last_period_avg"]}/5')

    col3.metric(
        "Change",
        f'{trend["change"]:+.2f}',
        delta_color="inverse" if trend["change"] < 0 else "normal",
    )

    for chart_function in (
        create_feedback_volume_trend_chart,
        create_average_rating_trend_chart,
    ):

        chart = chart_function(records)

        if chart is not None:
            st.plotly_chart(chart, use_container_width=True)
