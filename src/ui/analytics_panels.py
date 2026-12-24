import streamlit as st

from src.ui.components import (
    render_metric,
    render_chart,
    render_section,
)


def metric_grid(items, key, plots=None):

    with st.container(key=key):

        columns = st.columns(
            len(items),
            gap="small",
        )

        for i, (column, item) in enumerate(zip(columns, items)):

            label, value, decimals, suffix = item

            with column:

                render_metric(
                    label,
                    value,
                    decimals=decimals,
                    suffix=suffix,
                    trend=plots[i] if plots else "",
                )


def chart_pair(left, right, key, height=None):

    columns = st.columns(2, gap="small")

    for index, (column, figure) in enumerate(
        zip(columns, [left, right])
    ):

        if height is not None:
            figure.update_layout(height=height)

        with column:

            render_chart(
                figure,
                f"{key}_{index}",
            )


def export_table(
    table,
    title,
    key,
    columns=None,
):

    render_section(title)

    visible = (
        table[columns].copy()
        if columns is not None
        else table.copy()
    )

    visible = visible.rename(
        columns={
            "Gross_Profit": "Gross Profit",
            "Total_Cost": "Manufacturing Cost",
        }
    )

    if visible.empty:

        st.info(
            "No matching records for this analytical view."
        )

    else:

        st.dataframe(
            visible.round(4),
            hide_index=True,
        )

    st.download_button(
        "Export CSV",
        data=visible.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=f"nassau_{key}.csv",
        mime="text/csv",
        key=f"export_{key}",
        on_click="ignore",
    )