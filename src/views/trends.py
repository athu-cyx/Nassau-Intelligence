import streamlit as st

from src.analytics.volatility import (
    analyze_volatility,
)

from src.visualization.volatility_charts import (
    monthly_margin_trend,
    monthly_margin_changes,
    grouped_margin_trend,
    volatility_ranking,
    yearly_comparison,
)

from src.ui.components import render_chart

from src.ui.analytics_panels import (
    metric_grid,
    chart_pair,
    export_table,
)


def render_trends(df, filters):

    tables, summary = analyze_volatility(df)

    st.caption(
        "Analyze historical margin variability "
        "and monthly financial performance."
    )

    from src.ui.card_plots import card_plots
    plots = card_plots(df, "trends", filters.margin_threshold)
    metric_grid(
        [
            (
                "Observed Months",
                summary["Observed Months"],
                0, "",
            ),
            (
                "Margin Volatility",
                summary["Margin Volatility (pp)"],
                4, " pp",
            ),
            (
                "Highest Monthly Margin",
                summary["Maximum Margin (%)"],
                2, "%",
            ),
            (
                "Lowest Monthly Margin",
                summary["Minimum Margin (%)"],
                2, "%",
            ),
        ],
        "ni_primary", plots=plots[:4],
    )

    st.info(
        f"Historical stability: "
        f"{summary['Stability Status']}. "
        f"Evidence: {summary['Evidence Status']}."
    )

    monthly = tables["monthly_performance"]

    render_chart(
        monthly_margin_trend(monthly),
        "trends_monthly",
    )

    chart_pair(
        monthly_margin_changes(monthly),
        yearly_comparison(
            tables["yearly_performance"]
        ),
        "trends_comparison",
        height=450,
    )

    from src.ui.scenario_panels import growth_panel
    growth_panel(monthly)
    render_outlook(monthly, filters)

    render_chart(
        grouped_margin_trend(
            tables["division_monthly_performance"],
            "Division",
            "Division Monthly Margin Trends",
        ),
        "trends_divisions",
    )

    render_chart(
        grouped_margin_trend(
            tables["product_monthly_performance"],
            "Product Name",
            "Product Monthly Margin Trends",
        ),
        "trends_products",
    )

    chart_pair(
        volatility_ranking(
            tables["product_volatility"],
            "Product Name",
            "Product Margin Volatility",
        ),
        volatility_ranking(
            tables["division_volatility"],
            "Division",
            "Division Margin Volatility",
        ),
        "trends_volatility",
        height=600,
    )

    export_table(
        tables["product_volatility"],
        "Product financial stability",
        "product_volatility",
    )

    export_table(
        tables["division_volatility"],
        "Division financial stability",
        "division_volatility",
    )

    export_table(
        tables["monthly_performance"],
        "Monthly financial performance",
        "monthly_financial",
    )

    export_table(
        tables["yearly_performance"],
        "Yearly financial performance",
        "yearly_financial",
    )

    st.caption(
        "Volatility requires at least two observed months. "
        "Missing months are not treated as zero margins. "
        "Partial periods require cautious comparison."
    )

def render_outlook(monthly, filters):
    from src.analytics.brief import outlook

    with st.container(border=True):
        st.subheader("Next-month outlook")
        result = outlook(monthly, filters.start_date, filters.end_date)
        if result is None:
            st.caption("Select at least 15 consecutive observed months and finish on a month-end. "
                       "The outlook excludes an incomplete starting month.")
            return
        month, n, table = result
        st.write(f"**{month}** · Illustrative 80% prediction intervals")
        st.dataframe(table.style.format(precision=2, thousands=","), hide_index=True)
        st.caption(f"Baseline = mean of the last three months. Bands use {n} rolling one-month "
                   "absolute errors. Each historical forecast used only the preceding three months. "
                   "Revenue has a zero floor. Seasonality, trends and limited history can reduce "
                   "coverage. These estimates assume the existing sales mix continues.")
