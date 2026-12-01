import math
import re

import streamlit as st


def format_number(value, decimals=2, suffix=""):

    if value is None:
        return "Unavailable"

    try:

        value = float(value)

        if not math.isfinite(value):
            return "Unavailable"

        return f"{value:,.{decimals}f}{suffix}"

    except (TypeError, ValueError):

        return "Unavailable"


def render_metric(
    label,
    value,
    decimals=2,
    suffix="",
    description=None,
):

    slug = re.sub(
        r"[^a-z0-9]+",
        "_",
        label.lower(),
    ).strip("_")

    with st.container(
        border=True,
        key=f"ni_kpi_{slug}",
    ):

        st.metric(
            label,
            format_number(
                value,
                decimals=decimals,
                suffix=suffix,
            ),
            help=description,
        )


def render_chart(figure, key):

    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={
            "family": "Inter, Segoe UI, Arial",
            "color": "#D4D4D8",
            "size": 11,
        },
        title={
            "font": {
                "size": 15,
                "color": "#FAFAFA",
            },
            "x": 0.02,
            "xanchor": "left",
        },
        hoverlabel={
            "bgcolor": "#18181B",
            "font_color": "#FAFAFA",
            "bordercolor": "#52525B",
        },
    )

    figure.update_xaxes(
        gridcolor="#252529",
        zerolinecolor="#303038",
        automargin=True,
    )

    figure.update_yaxes(
        gridcolor="#252529",
        zerolinecolor="#303038",
        automargin=True,
    )

    with st.container(
        border=True,
        key=f"ni_chart_{key}",
    ):

        st.plotly_chart(
            figure,
            theme=None,
            key=key,
            config={
                "displaylogo": False,
                "responsive": True,
                "scrollZoom": False,
            },
        )


def render_section(title, description=None):

    st.subheader(title)

    if description:
        st.caption(description)