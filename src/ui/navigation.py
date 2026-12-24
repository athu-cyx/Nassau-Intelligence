import streamlit as st
from src.release import BUILD as NAV_BUILD

from src.config import NAVIGATION
from src.data.loader import ROOT


def render_navigation():

    logo_path = ROOT / "assets/branding/logo.svg"

    logo = logo_path.read_text(encoding="utf-8")

    brand = (
        '<div class="ni-brand">'
        f'<div class="ni-brand-mark">{logo}</div>'
        '<div>'
        '<div class="ni-brand-name">Nassau Intelligence</div>'
        '<div class="ni-brand-subtitle">'
        'Candy Manufacturing</div>'
        '</div>'
        '</div>'
        '<div class="ni-label">Analytics workspace</div>'
    )

    with st.sidebar:

        st.markdown(
            brand,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Dashboard navigation",
            options=list(NAVIGATION),
            format_func=lambda name: (
                f"{NAVIGATION[name]['icon']}  {name}"
            ),
            label_visibility="collapsed",
            key="dashboard_navigation",
        )

        st.markdown(
            '<div class="ni-sidebar-foot">'
            f'<strong>Historical orders · {NAV_BUILD}</strong>'
            '<span>Source currency unspecified</span>'
            '</div>',
            unsafe_allow_html=True,
        )

        st.toggle("Light mode", key="ni_day")
        if st.button("Restore charts", help="Reset zoom and chart visibility without clearing filters."):
            st.session_state["ni_charts"] = st.session_state.get("ni_charts",0)+1

    return page
