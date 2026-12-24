import streamlit as st

from src.analytics.cost_analysis import (
    analyze_cost_structure,
    diagnostic_summary,
    risk_summary,
)

from src.visualization.diagnostic_charts import (
    product_cost_sales_scatter,
    cost_ratio_chart,
    margin_shortfall_chart,
    cost_reduction_chart,
    risk_distribution_chart,
    cost_sales_scatter_chart,
)

from src.ui.components import render_chart

from src.ui.analytics_panels import (
    metric_grid,
    chart_pair,
    export_table,
)


def render_diagnostics(df, filters):

    products, metadata = analyze_cost_structure(
        df,
        margin_threshold=filters.margin_threshold,
    )

    summary = diagnostic_summary(
        products,
        metadata,
    )

    st.caption(
        "Identify manufacturing cost pressures, "
        "margin risks and improvement scenarios."
    )

    from src.ui.card_plots import card_plots
    plots = card_plots(df, "diagnostics", filters.margin_threshold)
    metric_grid(
        [
            (
                "Portfolio Cost Ratio",
                metadata["portfolio_cost_ratio"],
                2, "%",
            ),
            (
                "Cost Heavy Products",
                summary["cost_heavy_products"],
                0, "",
            ),
            (
                "Below Margin Target",
                summary["margin_poor_products"],
                0, "",
            ),
            (
                "Repricing Candidates",
                summary["repricing_review_candidates"],
                0, "",
            ),
        ],
        "ni_primary", plots=plots[:4],
    )

    st.caption(
        f"Current margin target: "
        f"{filters.margin_threshold:.1f}%"
    )

    st.caption("Risk measures margin severity. Action priority also reflects impact and evidence.")
    chart_pair(
        product_cost_sales_scatter(
            products,
            metadata,
        ),
        risk_distribution_chart(products),
        "cost_risk",
        height=470,
    )

    chart_pair(
        cost_ratio_chart(products, metadata),
        margin_shortfall_chart(products),
        "cost_margin",
        height=620,
    )

    render_chart(
        cost_sales_scatter_chart(df),
        "cost_order_line_scatter",
    )

    st.caption("Identical order lines share a point. Hover to see the line count.")
    from src.ui.scenario_panels import price_panel
    price_panel(products, filters.margin_threshold)

    st.subheader("Financial improvement scenarios")

    st.warning(
        "Illustrative calculations only. Cost reductions "
        "and revenue increases are alternative scenarios, "
        "not guaranteed savings or forecasts."
    )

    metric_grid(
        [
            (
                "Illustrative Cost Reduction",
                summary["total_scenario_cost_reduction"],
                2, "",
            ),
            (
                "Cost Negotiation Candidates",
                summary["cost_negotiation_candidates"],
                0, "",
            ),
            (
                "Portfolio Review Candidates",
                summary["portfolio_review_candidates"],
                0, "",
            ),
        ],
        "ni_secondary", plots=plots[4:],
    )

    render_chart(
        cost_reduction_chart(products),
        "cost_reduction_scenario",
    )

    export_table(
        products,
        "Product cost and margin diagnostics",
        "cost_diagnostics",
        [
            "Product Name",
            "Revenue",
            "Total_Cost",
            "Gross_Profit",
            "Gross Margin (%)",
            "Cost Ratio (%)",
            "Margin Shortfall (pp)",
            "Risk Level", "Priority", "Score",
            "Diagnostic Recommendation",
        ],
    )

    export_table(
        products,
        "Illustrative financial improvement scenarios",
        "cost_scenarios",
        [
            "Product Name",
            "Maximum Target Cost",
            "Required Cost Reduction",
            "Required Cost Reduction (%)",
            "Target Revenue at Current Cost",
            "Required Revenue Increase",
            "Required Revenue Increase (%)",
        ],
    )

    export_table(
        risk_summary(products),
        "Risk distribution summary",
        "cost_risk_summary",
    )