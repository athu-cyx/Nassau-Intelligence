import plotly.express as px
import plotly.graph_objects as go

from src.visualization.eda_charts import (
    apply_theme,
    cost_sales_scatter_chart,
    BLUE,
    GREEN,
    RED,
)


RISK_COLORS = {
    "Critical": "#DC2626",
    "High": "#F87171",
    "Moderate": "#FBBF24",
    "Low": "#4BCFA0",
}


def product_cost_sales_scatter(products, metadata):

    fig = px.scatter(
        products,
        x="Revenue",
        y="Total_Cost",
        color="Risk Level",
        color_discrete_map=RISK_COLORS,
        size="Revenue",
        size_max=45,
        hover_name="Product Name",
        hover_data=[
            "Gross_Profit",
            "Gross Margin (%)",
            "Cost Ratio (%)",
            "Records",
        ],
    )

    if not products.empty:

        maximum = float(products["Revenue"].max())

        fig.add_trace(
            go.Scatter(
                x=[0, maximum],
                y=[0, maximum],
                mode="lines",
                name="Break-even cost",
                line={
                    "color": RED,
                    "dash": "dash",
                },
            )
        )

        target = metadata["margin_threshold"]

        if target is not None:

            target_cost = maximum * (
                1 - target / 100
            )

            fig.add_trace(
                go.Scatter(
                    x=[0, maximum],
                    y=[0, target_cost],
                    mode="lines",
                    name="Target cost boundary",
                    line={
                        "color": GREEN,
                        "dash": "dot",
                    },
                )
            )

    fig.update_xaxes(title="Product Revenue")
    fig.update_yaxes(title="Manufacturing Cost")

    return apply_theme(
        fig,
        "Product Manufacturing Cost vs Revenue",
        height=600,
    )


def cost_ratio_chart(products, metadata):

    data = products.sort_values(
        "Cost Ratio (%)",
        ascending=True,
    )

    fig = px.bar(
        data,
        x="Cost Ratio (%)",
        y="Product Name",
        orientation="h",
        color="Risk Level",
        color_discrete_map=RISK_COLORS,
        hover_data=[
            "Total_Cost",
            "Revenue",
            "Gross Margin (%)",
        ],
    )

    target = metadata["margin_threshold"]

    if target is not None:

        fig.add_vline(
            x=100-target,
            line_dash="dash",
            line_color="#FBBF24",
            annotation_text="Target cost ratio",
        )

    fig.update_xaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Product Manufacturing Cost Ratios",
        height=700,
    )


def margin_shortfall_chart(products):

    data = products.sort_values(
        "Margin Shortfall (pp)",
        ascending=True,
    )

    fig = px.bar(
        data,
        x="Margin Shortfall (pp)",
        y="Product Name",
        orientation="h",
        color="Risk Level",
        color_discrete_map=RISK_COLORS,
        hover_data=[
            "Gross Margin (%)",
            "Gross_Profit",
            "Revenue",
        ],
    )

    return apply_theme(
        fig,
        "Margin Shortfall Against Selected Target",
        height=700,
    )


def cost_reduction_chart(products):

    data = products.loc[
        products["Required Cost Reduction"].gt(0)
    ].sort_values(
        "Required Cost Reduction",
        ascending=True,
    )

    fig = px.bar(
        data,
        x="Required Cost Reduction",
        y="Product Name",
        orientation="h",
        color_discrete_sequence=[BLUE],
        hover_data=[
            "Total_Cost",
            "Maximum Target Cost",
            "Required Cost Reduction (%)",
        ],
    )

    if data.empty:
        fig.add_annotation(
            text="No cost reduction required at selected target",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )

    return apply_theme(
        fig,
        "Illustrative Cost Reduction Scenario",
        height=550,
    )


def risk_distribution_chart(products):

    counts = (
        products["Risk Level"]
        .value_counts()
        .rename_axis("Risk Level")
        .reset_index(name="Products")
    )

    fig = px.bar(
        counts,
        x="Risk Level",
        y="Products",
        color="Risk Level",
        color_discrete_map=RISK_COLORS,
        category_orders={
            "Risk Level": [
                "Critical",
                "High",
                "Moderate",
                "Low",
            ]
        },
    )

    fig.update_layout(showlegend=False)
    fig.update_yaxes(dtick=1)

    return apply_theme(
        fig,
        "Product Margin Risk Distribution",
    )


def build_diagnostic_charts(df, products, metadata):

    return {
        "01_order_line_cost_sales":
            cost_sales_scatter_chart(df),

        "02_product_cost_sales":
            product_cost_sales_scatter(
                products, metadata
            ),

        "03_cost_ratios":
            cost_ratio_chart(products, metadata),

        "04_margin_shortfall":
            margin_shortfall_chart(products),

        "05_cost_reduction_scenario":
            cost_reduction_chart(products),

        "06_risk_distribution":
            risk_distribution_chart(products),
    }
