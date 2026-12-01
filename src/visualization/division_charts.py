import plotly.express as px
import plotly.graph_objects as go

from src.visualization.eda_charts import (
    apply_theme,
    BLUE,
    GREEN,
    RED,
    MUTED,
)

from src.analytics.divisions import (
    division_margin_distribution,
    division_monthly_performance,
)


DIVISION_COLORS = {
    "Chocolate": "#689DFA",
    "Sugar": "#4BCFA0",
    "Other": "#A78BFA",
}


def revenue_profit_comparison(divisions):

    fig = go.Figure()

    for column, label, color in [
        ("Revenue", "Revenue", BLUE),
        ("Gross_Profit", "Gross Profit", GREEN),
        ("Total_Cost", "Manufacturing Cost", RED),
    ]:

        fig.add_bar(
            x=divisions["Division"],
            y=divisions[column],
            name=label,
            marker_color=color,
            hovertemplate=(
                "%{x}<br>%{y:,.2f}"
                "<extra>%{fullData.name}</extra>"
            ),
        )

    fig.update_layout(barmode="group")

    return apply_theme(
        fig,
        "Division Financial Performance",
    )


def division_margin_comparison(divisions, portfolio_margin):

    data = divisions.sort_values(
        "Gross Margin (%)",
        ascending=False,
    )

    fig = go.Figure()

    for column, label, color in [
        ("Gross Margin (%)", "Weighted Margin", GREEN),
        (
            "Average Product Margin (%)",
            "Average Product Margin",
            BLUE,
        ),
        (
            "Average Transaction Margin (%)",
            "Average Transaction Margin",
            "#A78BFA",
        ),
    ]:

        fig.add_bar(
            x=data["Division"],
            y=data[column],
            name=label,
            marker_color=color,
        )

    if portfolio_margin is not None:

        fig.add_hline(
            y=portfolio_margin,
            line_dash="dash",
            line_color="#FBBF24",
            annotation_text="Portfolio margin",
        )

    fig.update_layout(barmode="group")

    fig.update_yaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Division Margin Comparison",
        height=500,
    )


def margin_distribution_chart(df):

    products = division_margin_distribution(df)

    fig = px.box(
        products,
        x="Division",
        y="Gross Margin (%)",
        color="Division",
        color_discrete_map=DIVISION_COLORS,
        points="all",
        hover_name="Product Name",
        hover_data=[
            "Revenue",
            "Gross_Profit",
            "Records",
        ],
    )

    fig.update_yaxes(ticksuffix="%")

    fig.update_layout(showlegend=False)

    return apply_theme(
        fig,
        "Product Margin Distribution by Division",
        height=520,
    )


def contribution_comparison_chart(divisions):

    fig = go.Figure()

    fig.add_bar(
        x=divisions["Division"],
        y=divisions["Revenue Contribution (%)"],
        name="Revenue Contribution",
        marker_color=BLUE,
    )

    fig.add_bar(
        x=divisions["Division"],
        y=divisions["Profit Contribution (%)"],
        name="Profit Contribution",
        marker_color=GREEN,
    )

    fig.update_layout(barmode="group")
    fig.update_yaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Revenue vs Profit Contribution",
    )


def financial_efficiency_chart(divisions):

    data = divisions.sort_values(
        "Financial Efficiency Index",
        ascending=True,
    )

    colors = [
        GREEN if value >= 1
        else RED if value < 1
        else MUTED
        for value in data["Financial Efficiency Index"]
    ]

    fig = go.Figure(
        go.Bar(
            x=data["Financial Efficiency Index"],
            y=data["Division"],
            orientation="h",
            marker_color=colors,
            hovertemplate=(
                "%{y}<br>Efficiency: %{x:.3f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_vline(
        x=1,
        line_dash="dash",
        line_color="#FBBF24",
        annotation_text="Portfolio baseline",
    )

    return apply_theme(
        fig,
        "Relative Financial Efficiency Index",
    )


def division_monthly_margin_chart(df):

    monthly = division_monthly_performance(df)

    fig = px.line(
        monthly,
        x="Month",
        y="Gross Margin (%)",
        color="Division",
        color_discrete_map=DIVISION_COLORS,
        markers=True,
    )

    fig.update_traces(
        line_width=3,
        connectgaps=False,
    )

    fig.update_yaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Monthly Division Margin Trends",
        height=520,
    )


def build_division_charts(df, divisions, portfolio_margin):

    return {
        "01_revenue_profit_comparison":
            revenue_profit_comparison(divisions),

        "02_margin_comparison":
            division_margin_comparison(
                divisions,
                portfolio_margin,
            ),

        "03_margin_distribution":
            margin_distribution_chart(df),

        "04_revenue_profit_contribution":
            contribution_comparison_chart(divisions),

        "05_financial_efficiency":
            financial_efficiency_chart(divisions),

        "06_monthly_margin_trends":
            division_monthly_margin_chart(df),
    }
