from html import escape

import streamlit as st

from src.config import (
    APP_TITLE,
    APP_SUBTITLE,
    INSTITUTION,
    NAVIGATION,
)

from src.data.loader import ROOT


def apply_dashboard_style():

    style_files = [
        ROOT / "assets/styles/dashboard.css",
        ROOT / "assets/styles/premium.css",
        ROOT / "assets/styles/refinements.css",
    ]

    if st.session_state.get("ni_day", False):
        style_files.append(ROOT / "assets/styles/daylight.css")

    css = "\n".join(
        path.read_text(encoding="utf-8")
        for path in style_files
    )

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


def render_header(page):

    apply_dashboard_style()

    with st.container(key="ni_header"):

        left, right = st.columns([3, 1])

        with left:

            st.markdown(
                '<div class="ni-eyebrow">'
                'Nassau Candy Distributor'
                '</div>',
                unsafe_allow_html=True,
            )

            st.title(APP_TITLE)

            st.caption(APP_SUBTITLE)

        with right:

            st.markdown(
                '<div class="ni-status">'
                '<div class="ni-status-title">'
                '<span class="ni-status-dot"></span>'
                'Historical data'
                '</div>'
                '<div class="ni-status-sub">'
                'Source currency unspecified'
                '</div>'
                '</div>',
                unsafe_allow_html=True,
            )

    st.divider()

    st.header(page)

    description = NAVIGATION.get(
        page, {}
    ).get("description", "")

    if description:

        st.markdown(
            '<div class="ni-page-description">'
            f'{escape(description)}'
            '</div>',
            unsafe_allow_html=True,
        )


def render_filter_context(df, filters):

    items = [
        (
            "Period",
            f"{filters.start_date:%d %b %Y} - "
            f"{filters.end_date:%d %b %Y}",
        ),
        ("Division", filters.division),
        ("Records", f"{len(df):,}"),
        (
            "Margin target",
            f"{filters.margin_threshold:g}%",
        ),
    ]

    if filters.product_search.strip():

        items.append(
            ("Product", filters.product_search.strip())
        )

    chips = "".join(
        '<div class="ni-context-item">'
        f'<b>{escape(str(label))}</b>'
        f'<span>{escape(str(value))}</span>'
        '</div>'
        for label, value in items
    )

    st.markdown(
        f'<div class="ni-context">{chips}</div>',
        unsafe_allow_html=True,
    )


def render_footer():

    st.divider()

    st.caption(
        f"Nassau Intelligence / {INSTITUTION}"
    )

    st.caption(
        "Historical financial analytics. "
        "Gross profit is not net profit. "
        "Source currency is unspecified."
    )
