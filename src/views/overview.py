from src.ui.sparkline import monthly_sparkline
from src.ui.brief import overview_data, display, comparison, render_brief
import streamlit as st
from src.release import BUILD as OVERVIEW_BUILD

from src.ui.components import (
    render_metric,
    render_chart,
    render_section,
    format_number,
)


def render_metric_row(items, key, trends=None, deltas=None, total=0):

    with st.container(key=key):

        columns = st.columns(
            len(items),
            gap="small",
        )

        for column, item in zip(columns, items):

            with column:

                label, value, decimals, suffix = item

                shown, exact = display(label, value, decimals, suffix, total)
                render_metric(
                    display_value=shown,
                    description=exact,
                    delta=(comparison(label, deltas or {}) or "").lstrip("+") or None,
                    label=label,
                    value=value,
                    decimals=decimals,
                    suffix=suffix,
                    trend=(trends or {}).get(label, ""),
                )


def render_financial_metrics(metrics, products, monthly, deltas, secondary):
    trends = {
        label: monthly_sparkline(monthly, field, color)
        for label, field, color in [
            ("Total Revenue", "Revenue", "#8CAEFF"),
            ("Gross Profit", "Gross_Profit", "#4BCFA0"),
            ("Gross Margin", "Gross Margin (%)", "#4BCFA0"),
            ("Manufacturing Cost", "Total_Cost", "#FB9393"),
        ]
    }


    render_metric_row(
        [
            (
                "Total Revenue",
                metrics["total_revenue"],
                2, "",
            ),
            (
                "Gross Profit",
                metrics["gross_profit"],
                2, "",
            ),
            (
                "Gross Margin",
                metrics["gross_margin_percent"],
                2, "%",
            ),
            (
                "Manufacturing Cost",
                metrics["total_cost"],
                2, "",
            ),
        ],
        "ni_primary",
        trends, deltas,
    )

    render_metric_row(
        [
            (
                "Units Sold",
                metrics["total_units"],
                0, "",
            ),
            (
                "Profit per Unit",
                metrics["profit_per_unit"],
                4, "",
            ),
            (
                "Products",
                metrics["products"],
                0, "",
            ),
            (
                "Margin Volatility",
                metrics["margin_volatility_pp"],
                4, " pp",
            ),
            (
                "Below Target",
                products["Margin Risk Flag"].sum(),
                0, "",
            ),
        ],
        "ni_secondary", total=len(products),
        trends=dict(zip(("Units Sold", "Profit per Unit", "Products", "Margin Volatility", "Below Target"), secondary)),
    )


def compact_chart(figure, height=365):

    figure.update_layout(
        height=height,
        margin={
            "l": 15,
            "r": 15,
            "t": 65,
            "b": 55,
        },
        legend={
            "orientation": "h",
            "y": -0.20,
            "x": 0,
            "font": {"size": 10},
        },
    )

    return figure


@st.cache_data(show_spinner=False, max_entries=12)
def overview_charts(month, products, target):
    from src.visualization.summary import figures
    return figures(month, products, target)


def render_financial_charts(month, products, target):
    financial, margin, divisions, revenue = overview_charts(month, products, target)

    render_section(
        "Financial performance",
        "Historical revenue, gross profit and margin trends.",
    )

    left, right = st.columns([1.5, 1], gap="small")

    with left:

        render_chart(
            compact_chart(
                financial
            ),
            "overview_monthly_financial",
        )

    with right:

        render_chart(
            compact_chart(
                margin
            ),
            "overview_margin_trend",
        )


    return divisions, revenue


def render_portfolio_charts(divisions, revenue):

    render_section("Portfolio performance")

    left, right = st.columns([1, 1.5], gap="small")

    with left:

        render_chart(
            compact_chart(
                divisions,
                height=500,
            ),
            "overview_divisions",
        )

    with right:

        figure = revenue

        figure.update_layout(
            height=max(420,40*len(figure.data[0].y)+120),
            margin={
                "l": 15,
                "r": 15,
                "t": 65,
                "b": 45,
            },
        )

        render_chart(
            figure,
            "overview_product_revenue",
        )


def render_product_table(products):

    render_section("Product financial snapshot")

    columns = [
        "Product Name",
        "Division",
        "Revenue",
        "Gross_Profit",
        "Gross Margin (%)",
        "Profit per Unit",
        "Performance Category", "Priority", "Score", "Recommended Action",
    ]

    table = products[columns].rename(
        columns={"Gross_Profit": "Gross Profit"}
    )

    st.dataframe(
        table,
        hide_index=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(
                format="%.2f"
            ),
            "Gross Profit": st.column_config.NumberColumn(
                format="%.2f"
            ),
            "Gross Margin (%)":
                st.column_config.NumberColumn(
                    format="%.2f%%"
                ),
            "Profit per Unit":
                st.column_config.NumberColumn(
                    format="%.4f"
                ),
        },
    )

    st.download_button(
        "Export financial snapshot (CSV)",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="nassau_product_snapshot.csv",
        on_click="ignore",
        mime="text/csv",
    )


def render_overview(df, filters, full=None):

    metrics, products, monthly, (deltas, note), rows = overview_data(
        full if full is not None else df, filters
    )
    st.caption(note)
    from src.ui.card_plots import card_plots
    render_financial_metrics(metrics, products, monthly, deltas,
                             card_plots(df, "overview", filters.margin_threshold))
    slot = render_brief(filters, rows, metrics, note, deltas, products, monthly)
    if len(monthly) > 1:
        st.caption("Lines use separate scales. To date shows cumulative volatility. Gaps indicate missing months.")
    render_portfolio_charts(*render_financial_charts(monthly, products, filters.margin_threshold))
    from src.ui.scenario_panels import _waterfall
    _waterfall("Revenue to gross profit", ["Revenue","Cost","Gross profit"],
               [metrics["total_revenue"],-metrics["total_cost"],metrics["gross_profit"]],"actual_gp")
    st.caption("Revenue less manufacturing cost equals gross profit. Operating expenses are unavailable.")
    with st.expander("Data quality and methodology"):
        st.write(f"{len(df):,} lines · {len(monthly)} observed months · {df.Units.isna().sum()} missing "
                 f"unit counts · {df['Row ID'].duplicated().sum()} repeated row IDs.")
        st.write("Margin divides total gross profit by revenue. Volatility uses the population "
                 "standard deviation of observed monthly margins. Pareto uses positive product profits. "
                 "Incomplete unit counts suppress per-unit figures. Order dates define periods. "
                 "Shipping dates need separate validation. Source currency is unspecified.")
        from src.analytics.priority import policy_note
        st.caption(policy_note())
    render_product_table(products)
    from src.ui.brief import offer_pdf
    offer_pdf(slot,filters,rows,metrics,note,deltas,products,monthly)
