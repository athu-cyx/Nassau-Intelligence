import streamlit as st

from src.analytics.pareto import (
    analyze_concentration,
    dependency_indicators,
)

from src.visualization.pareto_charts import (
    pareto_chart,
    top_product_dependency_chart,
    core_portfolio_chart,
)

from src.ui.components import (
    render_chart,
    format_number,
)

from src.ui.analytics_panels import (
    metric_grid,
    chart_pair,
    export_table,
)


def render_concentration(df, filters):

    st.caption(
        "Measure financial dependency and the "
        "concentration of revenue and gross profit."
    )

    threshold = st.slider(
        "Pareto contribution threshold (%)",
        min_value=50,
        max_value=100,
        value=80,
        step=5,
        key="pareto_threshold",
    )

    revenue, profit, summary = (
        analyze_concentration(
            df,
            threshold=threshold,
        )
    )

    revenue_summary = summary["revenue"]
    profit_summary = summary["profit"]

    from src.ui.card_plots import card_plots
    plots = card_plots(df, "concentration", threshold)
    metric_grid(
        [
            (
                f"Products for {threshold}% Revenue",
                revenue_summary["required_products"],
                0, "",
            ),
            (
                f"Products for {threshold}% Profit",
                profit_summary["required_products"],
                0, "",
            ),
            (
                "Top 5 Revenue Share",
                revenue_summary["top_5_contribution_percent"],
                2, "%",
            ),
            (
                "Top 5 Profit Share",
                profit_summary["top_5_contribution_percent"],
                2, "%",
            ),
        ],
        "ni_primary", plots=plots[:4],
    )

    render_chart(
        pareto_chart(
            revenue,
            "Revenue",
            threshold,
        ),
        "concentration_revenue",
    )

    render_chart(
        pareto_chart(
            profit,
            "Gross Profit",
            threshold,
        ),
        "concentration_profit",
    )

    chart_pair(
        top_product_dependency_chart(summary),
        core_portfolio_chart(summary),
        "concentration_dependency",
        height=420,
    )

    from src.ui.scenario_panels import stress_panel
    stress_panel(profit)

    st.subheader("Internal portfolio concentration")

    metric_grid(
        [
            (
                "Revenue HHI",
                revenue_summary["hhi"],
                2, "",
            ),
            (
                "Profit HHI",
                profit_summary["hhi"],
                2, "",
            ),
            (
                "Effective Revenue Product Count",
                revenue_summary["effective_product_count"],
                2, "",
            ),
            (
                "Effective Profit Product Count",
                profit_summary["effective_product_count"],
                2, "",
            ),
        ],
        "ni_secondary", plots=plots[4:],
    )

    st.caption(
        "HHI measures internal financial concentration, "
        "not external market competition."
    )

    columns = [
        "Pareto Rank",
        "Product Name",
        "Individual Contribution (%)",
        "Cumulative Contribution (%)",
        "Core Contributor",
        "Concentration Status",
    ]

    export_table(
        revenue,
        "Revenue concentration leaderboard",
        "pareto_revenue",
        columns + ["Revenue"],
    )

    export_table(
        profit,
        "Gross profit concentration leaderboard",
        "pareto_profit",
        columns + ["Gross_Profit"],
    )

    export_table(
        dependency_indicators(summary),
        "Concentration indicators",
        "pareto_indicators",
    )

    st.caption(
        "Profit concentration uses positive gross profits. "
        "Loss-making products remain in the dataset."
    )