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
    trend="",
    display_value=None,
    delta=None,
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
            display_value if display_value is not None else format_number(
                value,
                decimals=decimals,
                suffix=suffix,
            ),
            help=description,
            delta=delta,
            delta_color="off" if label == "Manufacturing Cost" or (delta and delta.startswith("0")) else "normal",
        )


        if trend:
            st.markdown(trend, unsafe_allow_html=True)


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

    if figure.layout.legend.orientation == "h":
        figure.update_layout(
            legend=dict(x=0, xanchor="left", y=-0.26, yanchor="top",
                        title_text="", font_size=11),
        )

    if figure.layout.yaxis.title.text == "Product Name":
        names = list(dict.fromkeys(
            str(name) for trace in figure.data
            if getattr(trace, "orientation", None) == "h" and trace.y is not None
            for name in trace.y
        ))
        if names:
            import textwrap
            figure.update_yaxes(
                title_text="", tickmode="array", tickvals=names,
                ticktext=["<br>".join(textwrap.wrap(
                    name.removeprefix("Wonka Bar - "), 17, break_long_words=False
                )) for name in names],
                tickfont_size=10,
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
