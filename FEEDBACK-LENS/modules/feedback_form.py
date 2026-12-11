
"""Member 1: Customer feedback submission form and UI."""

import streamlit as st

from modules.storage import add_feedback


CATEGORIES = [
    "Product Quality",
    "Food Quality",
    "Customer Service",
    "Delivery",
    "Pricing",
    "Website/App",
]

RATING_OPTIONS = {
    "1 - Very Poor": 1,
    "2 - Poor": 2,
    "3 - Average": 3,
    "4 - Good": 4,
    "5 - Excellent": 5,
}


def render_feedback_form():
    """Render the feedback form and save valid submissions."""

    with st.form("customer_feedback_form", clear_on_submit=True):

        st.subheader("Tell us about your experience")

        name = st.text_input(
            "Your name",
            max_chars=80,
            placeholder="Enter your name",
        )

        category = st.selectbox(
            "Feedback category",
            CATEGORIES,
        )

        selected_rating = st.selectbox(
            "Your rating",
            list(RATING_OPTIONS.keys()),
            index=4,
        )

        rating = RATING_OPTIONS[selected_rating]

        comment = st.text_area(
            "Your feedback",
            max_chars=2000,
            placeholder="What went well? What could we improve?",
        )

        submitted = st.form_submit_button(
            "Submit feedback",
            use_container_width=True,
        )

    if submitted:

        if not name.strip():
            st.error("Please enter your name.")
            return

        if not comment.strip():
            st.error("Please write a short comment before submitting.")
            return

        feedback_data = {
            "name": name.strip(),
            "category": category,
            "rating": rating,
            "comment": comment.strip(),
        }

        result = add_feedback(feedback_data)

        if result:
            st.success(
                f"Thank you! Your feedback was saved with ID {result}."
            )
            st.info(
                "Your feedback is now available on the dashboard and analytics pages."
            )
        else:
            st.error(
                "We could not save your feedback. "
                "Please check the data file permissions and try again."
            )
