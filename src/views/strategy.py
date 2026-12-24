from html import escape

import streamlit as st

from src.analytics.recommendations import (
    build_recommendations,
)

from src.ui.analytics_panels import (
    metric_grid,
    export_table,
)


COLORS = {
    "Critical": "#F87171",
    "High": "#F87171",
    "Medium": "#FBBF24",
    "Monitor": "#8CAEFF",
}


def render_strategy(df, filters):

    recommendations = build_recommendations(
        df,
        margin_threshold=filters.margin_threshold,
    )

    from src.analytics.priority import POLICY
    st.caption(
        "Cost cuts assume fixed revenue. Price increases assume fixed volume and costs. "
        "These alternative scenarios close the same gap. Evidence reflects order-line coverage "
        "(limited below 10, moderate 10–49, stronger from 50), not certainty of a business outcome. "
        f"Shortfalls up to {POLICY.tolerance:g} pp are monitored unless the product loses money."
    )

    from src.ui.card_plots import action_plots
    plots = action_plots(recommendations)
    metric_grid(
        [
            (
                "Review Actions",
                len(recommendations),
                0, "",
            ),
            (
                "Critical / High",
                recommendations["Priority"]
                .isin(["Critical", "High"]).sum(),
                0, "",
            ),
            (
                "Medium Priority",
                recommendations["Priority"]
                .eq("Medium").sum(),
                0, "",
            ),
            (
                "Monitoring Actions",
                recommendations["Priority"]
                .eq("Monitor").sum(),
                0, "",
            ),
        ],
        "ni_primary", plots=plots[:4],
    )

    from src.ui.scenario_panels import opportunity_panel
    opportunity_panel(df, filters.margin_threshold)

    priority = st.selectbox(
        "Review priority",
        [
            "All priorities",
            "Critical",
            "High",
            "Medium",
            "Monitor",
        ],
        key="strategy_priority",
    )

    visible = (
        recommendations
        if priority == "All priorities"
        else recommendations.loc[
            recommendations["Priority"].eq(priority)
        ]
    )

    st.subheader("Strategic action plan")
    st.caption(
        "Actions are grouped by priority. Within each group, higher scores come first. "
        "Gap, area and name break ties. See Decision evidence for scoring. "
        "The priority selector affects the register and its export only. "
        "Summary cards and decision evidence use all globally filtered lines."
    )

    if visible.empty:

        st.info(
            "No recommendations match the selected priority."
        )

    for _, row in visible.iterrows():

        with st.container(border=True):

            color = COLORS.get(
                row["Priority"],
                "#A1A1AA",
            )

            label = escape(
                str(row["Priority"])
            )

            st.markdown(
                f'<span style="color:{color};'
                f'font-size:11px;font-weight:700;'
                f'letter-spacing:1px;">'
                f'{label.upper()} PRIORITY</span>',
                unsafe_allow_html=True,
            )

            st.markdown(
                f"**{row['Area']} | {row['Entity']}**"
            )

            st.caption(row["Evidence"])

            st.write(row["Recommended Action"])

    export_table(
        visible,
        "Strategic recommendations register",
        "strategic_recommendations",
    )

    st.warning(
        "These are analytical review suggestions, "
        "not automatic business decisions. "
        "Pricing changes and discontinuation require "
        "additional demand, operating cost and customer evidence."
    )
    from src.nassau_review.panel import render_review
    render_review(df, filters.margin_threshold)
