import plotly.express as px

from src.visualization.eda_charts import (
    apply_theme,
    BLUE,
    GREEN,
    RED,
)


CATEGORY_COLORS = {
    "Star Product": "#4BCFA0",
    "Margin Risk": "#F87171",
    "Growth Potential": "#689DFA",
    "Underperformer": "#FBBF24",
}


def profitability_leaderboard(products):

    data = products.sort_values(
        "Gross_Profit",
        ascending=True,
    )

    fig = px.bar(
        data,
        x="Gross_Profit",
        y="Product Name",
        orientation="h",
        color="Performance Category",
        color_discrete_map=CATEGORY_COLORS,
        hover_data=[
            "Revenue",
            "Gross Margin (%)",
            "Profit per Unit",
            "Records",
        ],
    )

    fig.update_xaxes(title="Gross Profit")

    return apply_theme(
        fig,
        "Product Gross Profit Leaderboard",
        height=700,
    )


def margin_leaderboard(products, threshold):

    data = products.sort_values(
        "Gross Margin (%)",
        ascending=True,
    )

    fig = px.bar(
        data,
        x="Gross Margin (%)",
        y="Product Name",
        orientation="h",
        color="Performance Category",
        color_discrete_map=CATEGORY_COLORS,
        hover_data=[
            "Gross_Profit",
            "Revenue",
            "Records",
        ],
    )

    if threshold is not None:

        fig.add_vline(
            x=threshold,
            line_dash="dash",
            line_color="#FBBF24",
            annotation_text="Margin threshold",
        )

    fig.update_xaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Product Gross Margin Leaderboard",
        height=700,
    )


def profitability_matrix(products, thresholds):

    data = products.copy()

    data["Bubble Size"] = data["Revenue"].abs()

    fig = px.scatter(
        data,
        x="Revenue",
        y="Gross Margin (%)",
        size="Bubble Size",
        size_max=40,
        color="Performance Category",
        color_discrete_map=CATEGORY_COLORS,
        hover_name="Product Name",
        hover_data=[
            "Gross_Profit",
            "Profit per Unit",
            "Records",
        ],
    )

    if thresholds["revenue_threshold"] is not None:

        fig.add_vline(
            x=thresholds["revenue_threshold"],
            line_dash="dash",
            line_color="#94A3B8",
        )

    if thresholds["margin_threshold"] is not None:

        fig.add_hline(
            y=thresholds["margin_threshold"],
            line_dash="dash",
            line_color="#94A3B8",
        )

    fig.update_yaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Product Performance Matrix",
        height=600,
    )


def profit_contribution_chart(products):

    data = products.sort_values(
        "Profit Contribution (%)",
        ascending=True,
    )

    fig = px.bar(
        data,
        x="Profit Contribution (%)",
        y="Product Name",
        orientation="h",
        color_discrete_sequence=[GREEN],
        hover_data=[
            "Gross_Profit",
            "Gross Margin (%)",
        ],
    )

    fig.update_xaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Product Profit Contribution",
        height=700,
    )


def profit_per_unit_chart(products):

    data = products.sort_values(
        "Profit per Unit",
        ascending=True,
    )

    fig = px.bar(
        data,
        x="Profit per Unit",
        y="Product Name",
        orientation="h",
        color_discrete_sequence=[BLUE],
        hover_data=[
            "Units",
            "Gross_Profit",
            "Records",
        ],
    )

    return apply_theme(
        fig,
        "Product Profit per Unit",
        height=700,
    )


def build_product_charts(products, thresholds):

    return {
        "01_profit_leaderboard":
            profitability_leaderboard(products),

        "02_margin_leaderboard":
            margin_leaderboard(
                products,
                thresholds["margin_threshold"],
            ),

        "03_profitability_matrix":
            profitability_matrix(
                products,
                thresholds,
            ),

        "04_profit_contribution":
            profit_contribution_chart(products),

        "05_profit_per_unit":
            profit_per_unit_chart(products),
    }
