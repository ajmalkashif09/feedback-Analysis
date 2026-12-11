
"""Feedback management, search, filters and attention controls."""

from datetime import date, datetime
import html

from .storage import (
    load_feedback,
    update_feedback,
    delete_feedback,
    set_needs_attention,
    is_needs_attention,
)

ALLOWED_STATUSES = ("New", "Under Review", "Resolved")

DISPLAY_FIELDS = (
    "id",
    "name",
    "category",
    "rating",
    "status",
    "date",
)


def _to_rating(value):
    """Convert a rating to an integer, or return None."""
    try:
        rating = int(value)
        return rating if 1 <= rating <= 5 else None
    except (TypeError, ValueError):
        return None


def get_priority(rating):
    """Classify feedback using its rating."""
    rating = _to_rating(rating)

    if rating in (1, 2):
        return "High"
    if rating == 3:
        return "Medium"
    if rating in (4, 5):
        return "Low"

    return "Unknown"


def get_sentiment(rating):
    """Calculate a simple sentiment label from the rating."""
    rating = _to_rating(rating)

    if rating in (1, 2):
        return "Negative"
    if rating == 3:
        return "Neutral"
    if rating in (4, 5):
        return "Positive"

    return "Unknown"


def search_feedback(records, keyword):
    """Search ID, name, category and comment."""
    records = list(records or [])
    keyword = str(keyword or "").strip().casefold()

    if not keyword:
        return records

    searchable_fields = ("id", "name", "category", "comment")

    return [
        record
        for record in records
        if isinstance(record, dict)
        and any(
            keyword in str(record.get(field, "")).casefold()
            for field in searchable_fields
        )
    ]


def filter_feedback(
    records,
    rating=None,
    category=None,
    status=None,
    priority=None,
    needs_attention=None,
):
    """Filter feedback using any combination of available filters."""
    results = [
        record for record in list(records or [])
        if isinstance(record, dict)
    ]

    if rating not in (None, "", "All"):
        selected_rating = _to_rating(rating)

        if selected_rating is None:
            return []

        results = [
            record for record in results
            if _to_rating(record.get("rating")) == selected_rating
        ]

    if category not in (None, "", "All"):
        selected_category = str(category).strip().casefold()

        results = [
            record for record in results
            if str(record.get("category", "")).strip().casefold()
            == selected_category
        ]

    if status not in (None, "", "All"):
        selected_status = str(status).strip().casefold()

        results = [
            record for record in results
            if str(record.get("status", "New")).strip().casefold()
            == selected_status
        ]

    if priority not in (None, "", "All"):
        results = [
            record for record in results
            if get_priority(record.get("rating")) == priority
        ]

    if needs_attention == "Yes":
        results = [
            record for record in results
            if is_needs_attention(record)
        ]

    elif needs_attention == "No":
        results = [
            record for record in results
            if not is_needs_attention(record)
        ]

    return results


def update_feedback_status(feedback_id, new_status):
    """Update only the workflow status."""
    if new_status not in ALLOWED_STATUSES:
        raise ValueError(
            "Status must be New, Under Review, or Resolved."
        )

    return update_feedback(feedback_id, {"status": new_status})


def update_attention_status(feedback_id, attention_value):
    """Mark or unmark a feedback record for attention."""
    if type(attention_value) is not bool:
        raise ValueError("Attention value must be True or False.")

    return set_needs_attention(feedback_id, attention_value)


def _date_key(record):
    """Return a sortable date for YYYY-MM-DD dates."""
    value = str(record.get("date", "")).strip()

    if not value:
        return date.min

    try:
        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        ).date()
    except ValueError:
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return date.min


def _get_streamlit():
    """Load Streamlit only when the page is displayed."""
    import streamlit
    return streamlit


def render_management_page(records):
    """Render the feedback management page."""
    st = _get_streamlit()

    if records is None:
        records = load_feedback()

    records = [
        record for record in list(records or [])
        if isinstance(record, dict)
    ]

    st.title("Feedback Management")
    st.caption(
        "Search feedback, monitor complaints and manage follow-up."
    )

    if not records:
        st.info("No feedback records are available yet.")
        return

    # Quick overview
    total = len(records)
    attention_count = sum(
        1 for record in records
        if is_needs_attention(record)
    )
    unresolved_count = sum(
        1 for record in records
        if record.get("status", "New") != "Resolved"
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Total feedback", total)
    c2.metric("Needs Attention", attention_count)
    c3.metric("Unresolved", unresolved_count)

    st.divider()

    # Search
    st.subheader("Search and filters")

    keyword = st.text_input(
        "Search by ID, name, category or comment",
        key="management_search",
        placeholder="Type a name, feedback ID or keyword...",
    )

    # Filter options
    col1, col2, col3 = st.columns(3)

    ratings = ["All", "1", "2", "3", "4", "5"]

    categories = ["All"] + sorted({
        str(record.get("category", "")).strip()
        for record in records
        if str(record.get("category", "")).strip()
    })

    statuses = ["All", *ALLOWED_STATUSES]
    priorities = ["All", "High", "Medium", "Low"]
    attention_options = ["All", "Yes", "No"]

    with col1:
        selected_rating = st.selectbox(
            "Rating",
            ratings,
            key="management_rating_filter",
        )

        selected_category = st.selectbox(
            "Category",
            categories,
            key="management_category_filter",
        )

    with col2:
        selected_status = st.selectbox(
            "Status",
            statuses,
            key="management_status_filter",
        )

        selected_priority = st.selectbox(
            "Priority",
            priorities,
            key="management_priority_filter",
        )

    with col3:
        selected_attention = st.selectbox(
            "Needs Attention",
            attention_options,
            key="management_attention_filter",
        )

        sort_order = st.selectbox(
            "Sort by date",
            ["Newest first", "Oldest first"],
            key="management_sort_order",
        )

    visible_records = search_feedback(records, keyword)

    visible_records = filter_feedback(
        visible_records,
        rating=selected_rating,
        category=selected_category,
        status=selected_status,
        priority=selected_priority,
        needs_attention=selected_attention,
    )

    visible_records.sort(
        key=_date_key,
        reverse=(sort_order == "Newest first"),
    )

    st.caption(f"Showing {len(visible_records)} of {total} records")

    # Feedback table
    st.subheader("Customer feedback")

    if visible_records:
        headers = "".join(
            f"<th>{html.escape(field.title())}</th>"
            for field in DISPLAY_FIELDS
        )

        body_rows = []

        for record in visible_records:
            cells = "".join(
                f"<td>{html.escape(str(record.get(field, '')))}</td>"
                for field in DISPLAY_FIELDS
            )

            attention_text = (
                "Yes" if is_needs_attention(record) else "No"
            )

            extra_cells = (
                f"<td>{html.escape(get_priority(record.get('rating')))}</td>"
                f"<td>{html.escape(get_sentiment(record.get('rating')))}</td>"
                f"<td>{attention_text}</td>"
            )

            body_rows.append(
                f"<tr>{cells}{extra_cells}</tr>"
            )

        headers += (
            "<th>Priority</th>"
            "<th>Sentiment</th>"
            "<th>Needs Attention</th>"
        )

        st.markdown(
            """
            <style>
            .feedback-table {
                width: 100%;
                border-collapse: collapse;
                font-size: 13px;
                background: #191F1D;
            }
            .feedback-table th {
                text-align: left;
                padding: 11px;
                background: #202925;
                color: #DAF1DE;
                border-bottom: 1px solid #35443B;
                white-space: nowrap;
            }
            .feedback-table td {
                padding: 11px;
                background: #191F1D;
                border-bottom: 1px solid #293832;
                color: #C5D9CB;
            }
            .feedback-table tbody tr:nth-child(even) {
                background: #1D2521;
            }
            .feedback-table tr:hover {
                background: #26332D;
            }
            </style>
            <div style="overflow-x:auto">
                <table class="feedback-table">
                    <thead>
                        <tr>""" + headers + """</tr>
                    </thead>
                    <tbody>""" + "".join(body_rows) + """</tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.info("No feedback matches these filters.")

    st.divider()

    # Select a record to manage
    st.subheader("Manage an individual record")

    record_ids = [
        str(record.get("id", ""))
        for record in records
        if record.get("id")
    ]

    if not record_ids:
        st.warning("No valid feedback IDs were found.")
        return

    selected_id = st.selectbox(
        "Choose a feedback record",
        record_ids,
        key="management_selected_id",
    )

    selected_record = next(
        (
            record for record in records
            if str(record.get("id", "")) == selected_id
        ),
        None,
    )

    if selected_record is None:
        st.warning("The selected feedback record could not be found.")
        return

    # Record details
    with st.expander("View customer feedback details", expanded=True):
        left, right = st.columns(2)

        left.write(f"**Feedback ID:** {selected_record.get('id', '')}")
        left.write(f"**Customer:** {selected_record.get('name', '')}")
        left.write(f"**Category:** {selected_record.get('category', '')}")
        left.write(f"**Date:** {selected_record.get('date', '')}")

        right.write(f"**Rating:** {selected_record.get('rating', '')}/5")
        right.write(
            f"**Priority:** {get_priority(selected_record.get('rating'))}"
        )
        right.write(
            f"**Sentiment:** {get_sentiment(selected_record.get('rating'))}"
        )
        right.write(
            f"**Status:** {selected_record.get('status', 'New')}"
        )
        right.write(
            "**Needs Attention:** "
            + ("Yes" if is_needs_attention(selected_record) else "No")
        )

        st.write("**Customer comment**")
        st.write(selected_record.get("comment", ""))

    # Attention control
   
    # Attention control
    st.subheader("Attention control")

    currently_flagged = is_needs_attention(selected_record)

    if currently_flagged:
        st.markdown(
            """
            <div style="
                background: #202925;
                border: 1px solid #235347;
                border-left: 4px solid #8EB69B;
                border-radius: 8px;
                padding: 12px 16px;
                color: #DAF1DE;
                font-size: 14px;
            ">
                This feedback is marked as Needs Attention.
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Consistent gap between notification and button
        st.markdown(
            "<div style='height: 12px;'></div>",
            unsafe_allow_html=True,
        )

        if st.button(
            "Remove Needs Attention",
            key=f"remove_attention_{selected_id}",
        ):
            try:
                result = update_attention_status(
                    selected_record.get("id"),
                    False,
                )

                if result is False:
                    st.error("Could not remove the attention flag.")
                else:
                    st.success("Attention flag removed.")
                    st.rerun()

            except Exception as exc:
                st.error(f"Could not update attention: {exc}")

    else:
        # Keep Streamlit's original blue info notification
        st.info("This feedback is not currently flagged.")

        # Same gap as the marked state
        st.markdown(
            "<div style='height: 12px;'></div>",
            unsafe_allow_html=True,
        )

        if st.button(
            "Mark as Needs Attention",
            key=f"add_attention_{selected_id}",
        ):
            try:
                result = update_attention_status(
                    selected_record.get("id"),
                    True,
                )

                if result is False:
                    st.error("Could not mark this feedback.")
                else:
                    st.success("Feedback marked as Needs Attention.")
                    st.rerun()

            except Exception as exc:
                st.error(f"Could not update attention: {exc}")


    # Status control
    st.subheader("Update workflow status")

    current_status = selected_record.get("status", "New")

    if current_status not in ALLOWED_STATUSES:
        current_status = "New"

    new_status = st.selectbox(
        "Follow-up status",
        ALLOWED_STATUSES,
        index=ALLOWED_STATUSES.index(current_status),
        key=f"management_status_{selected_id}",
    )

    if st.button(
        "Save status",
        key=f"management_save_status_{selected_id}",
    ):
        try:
            result = update_feedback_status(
                selected_record.get("id"),
                new_status,
            )

            if result is False:
                st.error("Status update failed.")
            else:
                st.success("Feedback status updated.")
                st.rerun()

        except Exception as exc:
            st.error(f"Could not update status: {exc}")

    # Delete control
    st.divider()
    st.subheader("Delete feedback")

    confirmed = st.checkbox(
        f"I confirm that I want to delete feedback {selected_id}.",
        key=f"management_confirm_delete_{selected_id}",
    )

    if st.button(
        "Delete selected feedback",
        disabled=not confirmed,
        key=f"management_delete_{selected_id}",
    ):
        try:
            result = delete_feedback(selected_record.get("id"))

            if result is False:
                st.error("Deletion failed. Check the feedback ID.")
            else:
                st.success("Feedback deleted.")
                st.rerun()

        except Exception as exc:
            st.error(f"Could not delete feedback: {exc}")
