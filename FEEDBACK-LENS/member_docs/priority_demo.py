"""Runnable preview of Member 5's priority module.

Run from this folder with:
    streamlit run priority_demo.py

Replace DEMO_RECORDS with records supplied by the main app when integrating.
"""
import streamlit as st
from modules.priorities import render_priority_page

DEMO_RECORDS = [
    {
        "id": 1,
        "name": "Demo Customer 1",
        "category": "Service",
        "rating": 1,
        "comment": "The service was poor.",
        "date": "2026-11-29",
        "status": "Open",
    },
    {
        "id": 2,
        "name": "Demo Customer 2",
        "category": "Product",
        "rating": 3,
        "comment": "The product was average.",
        "date": "2026-11-29",
        "status": "Reviewed",
    },
    {
        "id": 3,
        "name": "Demo Customer 3",
        "category": "Delivery",
        "rating": 5,
        "comment": "Delivery was excellent.",
        "date": "2026-11-29",
        "status": "Closed",
    },
]

st.set_page_config(page_title="Priority Module Demo", page_icon="📊", layout="wide")
st.title("Customer Feedback — Priority Module")
st.caption("Demo data only. This preview does not read or write feedback.json.")
render_priority_page(DEMO_RECORDS)
