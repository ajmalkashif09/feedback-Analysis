
"""Main application entry point for FEEDBACK-LENS."""

import streamlit as st
import plotly.graph_objects as go

from modules.storage import load_feedback
from modules.analytics import (
    get_dashboard_metrics,
    render_analytics_page,
)
from modules.management import render_management_page
from modules.priorities import render_priority_page
from modules.feedback_form import render_feedback_form


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="FEEDBACK-LENS",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# DESIGN SYSTEM
# ==================================================

CUSTOM_CSS = """
<style>

:root {
    --background: #101817;
    --sidebar: #0D1514;
    --surface: #191F1D;
    --surface-2: #202925;
    --surface-3: #26332D;
    --green: #235347;
    --sage: #8EB69B;
    --mint: #DAF1DE;
    --muted: #A8BDB0;
    --border: #293832;
}

/* Main background */

.stApp {
    background:
        radial-gradient(
            ellipse at 85% 0%,
            rgba(35, 83, 71, 0.09),
            transparent 38%
        ),
        var(--background);
    color: var(--mint);
}

html, body, [class*="css"] {
    font-family: "Inter", "Segoe UI", sans-serif;
}

h1, h2, h3 {
    color: var(--mint) !important;
    font-weight: 650 !important;
    letter-spacing: -0.4px;
}

h1 {
    font-size: 2rem !important;
}

h2 {
    font-size: 1.45rem !important;
}

h3 {
    font-size: 1.12rem !important;
}

p, label {
    color: var(--mint);
}

.block-container {
    max-width: 1500px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}


/* ==================================================
   SIDEBAR
================================================== */

section[data-testid="stSidebar"] {
    background: var(--sidebar) !important;
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.8rem;
}

.brand-mark {
    color: var(--mint);
    font-size: 1.48rem;
    font-weight: 800;
    letter-spacing: 0.025em;
    white-space: nowrap;
}

.brand-mark span {
    color: var(--sage);
}

.brand-caption {
    color: var(--muted);
    font-size: 0.76rem;
    letter-spacing: 0.12em;
    margin-top: 5px;
}

section[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 0.38rem;
}

section[data-testid="stSidebar"] [role="radio"] {
    padding: 10px 11px;
    border-radius: 9px;
    transition: background 0.18s ease;
}

section[data-testid="stSidebar"] [role="radio"]:hover {
    background: #1D2924;
}

section[data-testid="stSidebar"] [role="radio"]:has(input:checked) {
    background: #235347 !important;
}

.stApp input[type="radio"] {
    accent-color: #8EB69B !important;
}

.sidebar-footer {
    color: #71877A;
    font-size: 0.74rem;
    padding-top: 18px;
    line-height: 1.6;
}


/* ==================================================
   DASHBOARD HERO
================================================== */

.hero {
    position: relative;
    overflow: hidden;
    padding: 28px 30px;
    border: 1px solid var(--border);
    border-radius: 15px;
    background: linear-gradient(
        110deg,
        #1B2822 0%,
        #17211D 42%,
        #101817 100%
    );
    margin-bottom: 22px;
}

.hero::after {
    content: "";
    position: absolute;
    width: 340px;
    height: 150px;
    right: -45px;
    bottom: -105px;
    border: 1px solid rgba(142, 182, 155, 0.19);
    border-radius: 50%;
    transform: rotate(-12deg);
    box-shadow:
        0 -12px 0 rgba(142, 182, 155, 0.035),
        0 -25px 0 rgba(142, 182, 155, 0.025);
    pointer-events: none;
}

.hero h1 {
    margin: 0 0 5px 0;
    font-size: 2.05rem !important;
    font-weight: 750 !important;
}

.hero p {
    color: var(--muted);
    font-size: 0.94rem;
    margin: 0;
}


/* ==================================================
   METRIC CARDS
================================================== */

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #202925,
        #191F1D
    );
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 15px 16px;
    min-height: 108px;
    transition: border-color 0.18s ease,
                transform 0.18s ease;
}

[data-testid="stMetric"]:hover {
    border-color: #496453;
    transform: translateY(-2px);
}

[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: 0.82rem !important;
}

[data-testid="stMetricValue"] {
    color: var(--mint) !important;
    font-size: 1.65rem !important;
    font-weight: 720 !important;
}


/* ==================================================
   LATEST FEEDBACK
================================================== */

.feedback-heading {
    color: var(--mint);
    font-size: 1.12rem;
    font-weight: 650;
    margin-bottom: 5px;
}

.feedback-subtitle {
    color: var(--muted);
    font-size: 0.82rem;
    margin-bottom: 15px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #191F1D;
    border-color: #293832;
    border-radius: 11px;
}


/* ==================================================
   GENERAL CONTAINERS
================================================== */

div[data-testid="stForm"],
div[data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 13px;
}

div[data-testid="stAlert"] {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
}


/* ==================================================
   INPUTS
================================================== */

.stApp div[data-baseweb="input"] > div,
.stApp div[data-baseweb="base-input"] {
    background: #232B27 !important;
    border: 1px solid #35443B !important;
    border-radius: 8px !important;
    box-shadow: none !important;
}

.stApp div[data-baseweb="input"] input,
.stApp div[data-baseweb="base-input"] input {
    background: transparent !important;
    color: var(--mint) !important;
    caret-color: var(--sage) !important;
}

.stApp input::placeholder,
.stApp textarea::placeholder {
    color: #9AAFA2 !important;
    opacity: 1 !important;
}

.stApp div[data-baseweb="textarea"] > div {
    background: #232B27 !important;
    border: 1px solid #35443B !important;
    border-radius: 8px !important;
    box-shadow: none !important;
}

.stApp div[data-baseweb="textarea"] textarea {
    background: transparent !important;
    color: var(--mint) !important;
    caret-color: var(--sage) !important;
}

.stApp div[data-baseweb="input"] > div:focus-within,
.stApp div[data-baseweb="textarea"] > div:focus-within {
    border-color: var(--sage) !important;
    box-shadow: 0 0 0 1px rgba(142, 182, 155, 0.15) !important;
}


/* ==================================================
   DROPDOWNS
================================================== */

.stApp div[data-baseweb="select"] > div {
    background: #232B27 !important;
    border: 1px solid #35443B !important;
    border-radius: 8px !important;
    box-shadow: none !important;
}

.stApp div[data-baseweb="select"] [role="combobox"] {
    background: #232B27 !important;
    color: var(--mint) !important;
}

.stApp div[data-baseweb="popover"],
.stApp div[data-baseweb="popover"] > div,
.stApp ul[role="listbox"] {
    background: #202925 !important;
    border-color: var(--border) !important;
}

.stApp li[role="option"] {
    background: #202925 !important;
    color: var(--mint) !important;
}

.stApp li[role="option"]:hover,
.stApp li[aria-selected="true"] {
    background: #263B32 !important;
    color: var(--mint) !important;
}

.stApp div[data-baseweb="select"] > div:focus-within {
    border-color: var(--sage) !important;
}


/* ==================================================
   BUTTONS
================================================== */

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: #235347;
    color: #DAF1DE;
    border: 1px solid #326957;
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.18s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #2C6655;
    border-color: #8EB69B;
    color: #DAF1DE;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(35, 83, 71, 0.2);
}

.stButton > button:active,
.stDownloadButton > button:active,
.stFormSubmitButton > button:active {
    transform: scale(0.98);
}


/* ==================================================
   CHART
================================================== */

div[data-testid="stPlotlyChart"] {
    background: #191F1D;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 8px;
}


/* ==================================================
   DIVIDERS
================================================== */

hr {
    border-color: var(--border);
}


/* ==================================================
   RESPONSIVE
================================================== */

@media (max-width: 768px) {

    .block-container {
        padding-top: 1rem;
    }

    .hero {
        padding: 21px;
    }

    .hero h1 {
        font-size: 1.7rem !important;
    }

    [data-testid="stMetric"] {
        padding: 12px;
    }

}

</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand-mark">
            FEEDBACK<span>-LENS</span>
        </div>

        <div class="brand-caption">
            CUSTOMER FEEDBACK SYSTEM
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    page_options = {
        "⌂   Dashboard": "Dashboard",
        "✎   Submit Feedback": "Submit Feedback",
        "▤   Manage Feedback": "Manage Feedback",
        "◷   Analytics": "Analytics",
        "⚑   Priority & Export": "Priority & Export",
    }

    selected_page = st.radio(
        "NAVIGATION",
        options=list(page_options.keys()),
        label_visibility="visible",
    )

    page = page_options[selected_page]

    st.markdown(
        """
        <div class="sidebar-footer">
            FEEDBACK-LENS<br>
            Customer Feedback Analysis System
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# LOAD FEEDBACK
# ==================================================

records = load_feedback()

if not isinstance(records, list):
    records = []


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    # Dashboard header

    st.markdown(
        """
        <div class="hero">
            <h1>FEEDBACK-LENS</h1>
            <p>Customer Feedback Analysis System</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Dashboard metrics

    metrics = get_dashboard_metrics(records)

    resolved_count = sum(
        1
        for record in records
        if isinstance(record, dict)
        and record.get("status") == "Resolved"
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Feedback",
        metrics["total_feedback"],
    )

    col2.metric(
        "Average Rating",
        f'{metrics["average_rating"]}/5',
    )

    col3.metric(
        "Under Review",
        metrics["under_review_feedback"],
    )

    col4.metric(
        "Needs Attention",
        metrics["needs_attention_feedback"],
    )

    col5.metric(
        "Resolved",
        resolved_count,
    )

    st.divider()

    # Dashboard content columns

    latest_column, chart_column = st.columns(
        [1.15, 0.85],
        gap="large",
    )


    # ----------------------------------------------
    # LATEST CUSTOMER FEEDBACK
    # ----------------------------------------------

    with latest_column:

        st.markdown(
            '<div class="feedback-heading">'
            'Latest Customer Feedback'
            '</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="feedback-subtitle">'
            'Recently submitted customer responses'
            '</div>',
            unsafe_allow_html=True,
        )

        latest_records = sorted(
            [
                record
                for record in records
                if isinstance(record, dict)
            ],
            key=lambda record: str(record.get("date", "")),
            reverse=True,
        )[:5]

        if latest_records:

            for item in latest_records:

                customer = str(
                    item.get("name", "Customer")
                )

                category = str(
                    item.get("category", "Uncategorised")
                )

                rating = str(
                    item.get("rating", "?")
                )

                feedback_date = str(
                    item.get("date", "")
                )

                feedback_id = str(
                    item.get("id", "")
                )

                status = str(
                    item.get("status", "New")
                )

                comment = str(
                    item.get("comment", "")
                )

                # Simple native Streamlit feedback card.
                # No raw HTML is used for customer data.

                with st.container(border=True):

                    st.markdown(f"**{customer}**")

                    st.caption(
                        f"{category}  ·  {rating}/5  ·  {feedback_date}"
                    )

                    st.write(
                        comment if comment else "No comment provided."
                    )

                    st.caption(
                        f"{feedback_id}  ·  {status}"
                    )

        else:

            st.info(
                "No feedback available yet. "
                "Open Submit Feedback to add the first record."
            )


    # ----------------------------------------------
    # RATING DISTRIBUTION
    # ----------------------------------------------

    with chart_column:

        st.markdown(
            '<div class="feedback-heading">'
            'Rating Distribution'
            '</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="feedback-subtitle">'
            'Customer ratings across all feedback'
            '</div>',
            unsafe_allow_html=True,
        )

        rating_counts = {
            rating: 0
            for rating in range(1, 6)
        }

        for record in records:

            if not isinstance(record, dict):
                continue

            try:
                rating = int(record.get("rating", 0))
            except (TypeError, ValueError):
                continue

            if rating in rating_counts:
                rating_counts[rating] += 1

        chart = go.Figure(
            data=[
                go.Bar(
                    x=[
                        "1 Star",
                        "2 Stars",
                        "3 Stars",
                        "4 Stars",
                        "5 Stars",
                    ],
                    y=[
                        rating_counts[1],
                        rating_counts[2],
                        rating_counts[3],
                        rating_counts[4],
                        rating_counts[5],
                    ],
                    marker=dict(
                        color=[
                            "#496456",
                            "#496456",
                            "#557D65",
                            "#6F9B7D",
                            "#8EB69B",
                        ],
                        line=dict(width=0),
                    ),
                    text=[
                        rating_counts[1],
                        rating_counts[2],
                        rating_counts[3],
                        rating_counts[4],
                        rating_counts[5],
                    ],
                    textposition="outside",
                    textfont=dict(
                        color="#DAF1DE",
                        size=12,
                    ),
                    hovertemplate=(
                        "%{x}<br>"
                        "Feedback: %{y}"
                        "<extra></extra>"
                    ),
                )
            ]
        )

        chart.update_layout(
            height=350,
            margin=dict(
                l=15,
                r=15,
                t=25,
                b=25,
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                family="Inter, Segoe UI, sans-serif",
                color="#A8BDB0",
                size=11,
            ),
            showlegend=False,
            xaxis=dict(
                showgrid=False,
                zeroline=False,
                linecolor="#293832",
                tickfont=dict(color="#A8BDB0"),
            ),
            yaxis=dict(
                title="Number of feedback responses",
                title_font=dict(
                    color="#A8BDB0",
                    size=11,
                ),
                showgrid=True,
                gridcolor="#293832",
                zeroline=False,
                rangemode="tozero",
                tickfont=dict(color="#A8BDB0"),
                dtick=1,
            ),
            bargap=0.42,
        )

        st.plotly_chart(
            chart,
            use_container_width=True,
            config={
                "displayModeBar": False,
                "responsive": True,
            },
        )


# ==================================================
# SUBMIT FEEDBACK
# ==================================================

elif page == "Submit Feedback":

    st.title("Submit Feedback")

    render_feedback_form()


# ==================================================
# MANAGE FEEDBACK
# ==================================================

elif page == "Manage Feedback":

    render_management_page(records)


# ==================================================
# ANALYTICS
# ==================================================

elif page == "Analytics":

    render_analytics_page(records)


# ==================================================
# PRIORITY AND EXPORT
# ==================================================

elif page == "Priority & Export":

    render_priority_page(records)
