from html import escape
from src.analytics.eda import monthly_summary
from src.ui.sparkline import monthly_sparkline

import streamlit as st

from src.analytics.kpis import calculate_kpis

from src.analytics.profitability import analyze_products

from src.visualization.eda_charts import (
    monthly_financial_chart,
    monthly_margin_chart,
    division_comparison_chart,
    product_revenue_chart,
)

from src.ui.components import (
    render_metric,
    render_chart,
    render_section,
    format_number,
)


def render_metric_row(items, key, trends=None):

    with st.container(key=key):

        columns = st.columns(
            len(items),
            gap="small",
        )

        for column, item in zip(columns, items):

            with column:

                label, value, decimals, suffix = item

                render_metric(
                    label,
                    value,
                    decimals=decimals,
                    suffix=suffix,
                    trend=(trends or {}).get(label, ""),
                )


def render_financial_metrics(metrics, products, monthly):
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
        trends,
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
                "Margin Review Products",
                products["Margin Risk Flag"].sum(),
                0, "",
            ),
        ],
        "ni_secondary",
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


def render_financial_charts(df):

    render_section(
        "Financial performance",
        "Historical revenue, gross profit and margin trends.",
    )

    left, right = st.columns([1.5, 1], gap="small")

    with left:

        render_chart(
            compact_chart(
                monthly_financial_chart(df)
            ),
            "overview_monthly_financial",
        )

    with right:

        render_chart(
            compact_chart(
                monthly_margin_chart(df)
            ),
            "overview_margin_trend",
        )


def render_insight(label, name, value, accent):

    label = escape(str(label))
    name = escape(str(name))
    value = escape(str(value))

    with st.container(border=True):

        st.markdown(
            f"""
            <div class="ni-insight">
                <div class="ni-insight-label">{label}</div>
                <div class="ni-insight-name">{name}</div>
                <div class="ni-insight-value"
                     style="color:{accent}">
                    {value}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_insights(products):

    render_section(
        "Portfolio highlights",
        "Leading products and areas requiring margin review.",
    )

    profit = products.loc[
        products["Gross_Profit"].idxmax()
    ]

    best_margin = products.loc[
        products["Gross Margin (%)"].idxmax()
    ]

    worst_margin = products.loc[
        products["Gross Margin (%)"].idxmin()
    ]

    left, middle, right = st.columns(
        3, gap="small"
    )

    with left:

        render_insight(
            "Highest gross profit",
            profit["Product Name"],
            format_number(profit["Gross_Profit"]),
            "#4BCFA0",
        )

    with middle:

        render_insight(
            "Highest gross margin",
            best_margin["Product Name"],
            format_number(
                best_margin["Gross Margin (%)"],
                suffix="%",
            ),
            "#8CAEFF",
        )

    with right:

        render_insight(
            "Lowest gross margin",
            worst_margin["Product Name"],
            format_number(
                worst_margin["Gross Margin (%)"],
                suffix="%",
            ),
            "#F87171",
        )


def render_portfolio_charts(df):

    render_section("Portfolio performance")

    left, right = st.columns([1, 1.5], gap="small")

    with left:

        render_chart(
            compact_chart(
                division_comparison_chart(df),
                height=500,
            ),
            "overview_divisions",
        )

    with right:

        figure = product_revenue_chart(df)

        figure.update_layout(
            height=500,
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
        "Performance Category",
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
        mime="text/csv",
    )


def render_overview(df, filters):

    metrics = calculate_kpis(df)

    products, _ = analyze_products(
        df,
        margin_threshold=filters.margin_threshold,
    )

    render_financial_metrics(metrics, products, monthly_summary(df))
    if df["Order Date"].dt.to_period("M").nunique() > 1:
        st.caption("Card lines show monthly values on separate scales. Gaps indicate missing months.")

    render_financial_charts(df)

    render_insights(products)

    render_portfolio_charts(df)

    render_product_table(products)