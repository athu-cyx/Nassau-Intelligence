import streamlit as st

from src.analytics.profitability import (
    analyze_products,
    performance_category_summary,
)

from src.visualization.product_charts import (
    profitability_leaderboard,
    margin_leaderboard,
    profitability_matrix,
    profit_contribution_chart,
    profit_per_unit_chart,
)

from src.ui.components import render_chart

from src.ui.analytics_panels import (
    metric_grid,
    chart_pair,
    export_table,
)


@st.cache_data(show_spinner=False, max_entries=16)
def product_figures(products, margin):
    return (profitability_leaderboard(products),margin_leaderboard(products,margin),
            profit_contribution_chart(products),profit_per_unit_chart(products))


def render_products(df, filters, full=None):

    products, thresholds = analyze_products(
        df,
        margin_threshold=filters.margin_threshold,
    )

    st.caption(
        "Compare product profitability, margin efficiency "
        "and financial contribution."
    )

    from src.ui.card_plots import card_plots
    plots = card_plots(df, "products", filters.margin_threshold)
    metric_grid(
        [
            ("Total Products", len(products), 0, ""),
            (
                "Product Gross Profit",
                products["Gross_Profit"].sum(),
                2, "",
            ),
            (
                "High Profit / High Margin",
                products["High Profit High Margin"].sum(),
                0, "",
            ),
            (
                "Margin Risk Products",
                products["Margin Risk Flag"].sum(),
                0, "",
            ),
        ],
        "ni_primary", plots=plots[:4],
    )

    from src.ui.detail import product_detail
    product_detail(df, products, filters, full)

    st.subheader("Profitability leaderboards")

    profit, margin, contribution, unit = product_figures(products, thresholds["margin_threshold"])
    chart_pair(
        profit, margin,
        "products_leaderboard",
        height=620,
    )

    st.subheader("Product performance matrix")

    render_chart(
        profitability_matrix(products, thresholds),
        "products_matrix",
    )

    chart_pair(
        contribution, unit,
        "products_contribution",
        height=620,
    )

    st.caption(
        "High sales and high profit are defined relative "
        "to the median product values in the selected data."
    )

    categories = [
        "All categories"
    ] + sorted(
        products["Performance Category"].unique().tolist()
    )

    category = st.selectbox(
        "Performance category",
        categories,
        key="product_category",
    )

    visible = (
        products
        if category == "All categories"
        else products.loc[
            products["Performance Category"].eq(category)
        ]
    )

    export_table(
        visible,
        "Product performance leaderboard",
        "product_performance",
        [
            "Product ID",
            "Product Name",
            "Division",
            "Revenue",
            "Gross_Profit",
            "Gross Margin (%)",
            "Profit per Unit",
            "Profit Contribution (%)",
            "Profit Rank",
            "Margin Rank",
            "Performance Category",
            "Small Sample Flag",
            "Margin severity", "Priority", "Score", "Recommended Action",
        ],
    )

    export_table(
        performance_category_summary(products),
        "Performance category summary",
        "product_categories",
    )

    st.caption(
        "Small-sample products require additional evidence "
        "before making portfolio decisions."
    )