import streamlit as st

from src.analytics.divisions import (
    analyze_divisions,
    division_analysis_summary,
    division_monthly_performance,
)

from src.visualization.division_charts import (
    revenue_profit_comparison,
    division_margin_comparison,
    margin_distribution_chart,
    contribution_comparison_chart,
    financial_efficiency_chart,
    division_monthly_margin_chart,
)

from src.ui.components import render_chart

from src.ui.analytics_panels import (
    metric_grid,
    chart_pair,
    export_table,
)


def render_divisions(df, filters):

    divisions = analyze_divisions(df)

    summary = division_analysis_summary(
        df,
        divisions,
    )

    st.caption(
        "Compare financial performance and margin "
        "efficiency across business divisions."
    )

    from src.ui.card_plots import card_plots
    plots = card_plots(df, "division_view", filters.margin_threshold)
    metric_grid(
        [
            ("Divisions", len(divisions), 0, ""),
            (
                "Portfolio Margin",
                summary["portfolio_margin_percent"],
                2, "%",
            ),
            (
                "Best Division Margin",
                summary["highest_margin_percent"],
                2, "%",
            ),
            (
                "Divisions Requiring Review",
                divisions["Structural Margin Risk Flag"].sum(),
                0, "",
            ),
        ],
        "ni_primary", plots=plots[:4],
    )

    st.info(
        f"Highest profit division: "
        f"{summary['highest_profit_division']} | "
        f"Highest margin division: "
        f"{summary['highest_margin_division']}"
    )

    chart_pair(
        revenue_profit_comparison(divisions),
        division_margin_comparison(
            divisions,
            summary["portfolio_margin_percent"],
        ),
        "division_financial",
        height=450,
    )

    chart_pair(
        contribution_comparison_chart(divisions),
        financial_efficiency_chart(divisions),
        "division_efficiency",
        height=450,
    )

    render_chart(
        margin_distribution_chart(df),
        "division_distribution",
    )

    render_chart(
        division_monthly_margin_chart(df),
        "division_monthly_trend",
    )

    export_table(
        divisions,
        "Division financial performance",
        "division_financial_performance",
        [
            "Division",
            "Revenue",
            "Gross_Profit",
            "Total_Cost",
            "Gross Margin (%)",
            "Average Product Margin (%)",
            "Average Transaction Margin (%)",
            "Product Count",
            "Margin Gap (pp)",
            "Contribution Gap (pp)",
            "Financial Efficiency Index",
            "Financial Status",
            "Recommended Action",
        ],
    )

    export_table(
        division_monthly_performance(df),
        "Monthly division performance",
        "division_monthly",
    )

    st.caption(
        "Below-portfolio margin is a screening indicator, "
        "not proof of permanent structural inefficiency."
    )