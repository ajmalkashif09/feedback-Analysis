
"""Small Pandas-free Streamlit UI helpers for FEEDBACK-LENS."""

import html
import uuid


def render_html_table(
    rows,
    *,
    empty_message="No records to display.",
    compact=False,
):
    """Render dictionaries as a styled HTML table without Pandas."""

    import streamlit as st

    if not rows:
        st.info(empty_message)
        return

    columns = list(rows[0].keys())

    header_cells = "".join(
        f"<th>{html.escape(str(column))}</th>"
        for column in columns
    )

    body_rows = []

    for row in rows:
        cells = "".join(
            f"<td>{html.escape(str(row.get(column, '')))}</td>"
            for column in columns
        )
        body_rows.append(f"<tr>{cells}</tr>")

    cell_padding = "9px 12px" if compact else "13px 15px"
    font_size = "12px" if compact else "13px"

    # A unique ID keeps the styling limited to this table.
    table_id = "feedback-lens-table-" + uuid.uuid4().hex

    table_html = (
        f'<div id="{table_id}" class="feedback-lens-table" '
        'style="overflow-x:auto;'
        'border:1px solid #293832;'
        'border-radius:12px;'
        'margin:8px 0 18px 0;'
        'background:#191F1D;">'

        '<table style="'
        'width:100%;'
        'border-collapse:collapse;'
        'background:#191F1D;'
        'color:#DAF1DE;'
        '">'

        f"<thead><tr>{header_cells}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        "</table>"
        "</div>"

        "<style>"

        f"#{table_id} th {{"
        f"padding:{cell_padding};"
        "text-align:left;"
        "color:#DAF1DE;"
        "background:#202925;"
        "border-bottom:1px solid #35443B;"
        f"font-size:{font_size};"
        "font-weight:650;"
        "white-space:nowrap;"
        "}"

        f"#{table_id} td {{"
        f"padding:{cell_padding};"
        "text-align:left;"
        "color:#C5D9CB;"
        "border-bottom:1px solid #293832;"
        f"font-size:{font_size};"
        "}"

        f"#{table_id} tbody tr {{"
        "background:#191F1D;"
        "transition:background 0.15s ease;"
        "}"

        f"#{table_id} tbody tr:nth-child(even) {{"
        "background:#1D2521;"
        "}"

        f"#{table_id} tbody tr:hover {{"
        "background:#26332D;"
        "}"

        f"#{table_id} tbody tr:last-child td {{"
        "border-bottom:0;"
        "}"

        "</style>"
    )

    st.markdown(table_html, unsafe_allow_html=True)
