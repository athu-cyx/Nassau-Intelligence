import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.visualization.eda_charts import (
    apply_theme,
    BLUE,
    GREEN,
    RED,
)


def monthly_margin_trend(monthly):

    fig = go.Figure()

    fig.add_scatter(
        x=monthly["Period"],
        y=monthly["Gross Margin (%)"],
        mode="lines+markers",
        name="Gross Margin",
        line={"color": GREEN, "width": 3},
        connectgaps=False,
        hovertemplate="%{x}<br>%{y:.3f}%<extra></extra>",
    )

    fig.update_yaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Monthly Gross Margin Performance",
    )


def monthly_margin_changes(monthly):

    data = monthly.dropna(
        subset=["Margin Change (pp)"]
    )

    colors = [
        GREEN if value >= 0 else RED
        for value in data["Margin Change (pp)"]
    ]

    fig = go.Figure(
        go.Bar(
            x=data["Period"],
            y=data["Margin Change (pp)"],
            marker_color=colors,
        )
    )

    fig.update_yaxes(
        title="Percentage-point change"
    )

    return apply_theme(
        fig,
        "Month-on-Month Margin Changes",
    )


def grouped_margin_trend(monthly, group_column, title):

    fig = go.Figure()

    if not monthly.empty:

        all_months = pd.period_range(
            monthly["Period"].min(),
            monthly["Period"].max(),
            freq="M",
        ).astype(str)

        for name, group in monthly.groupby(
            group_column,
            observed=True,
        ):

            margins = (
                group.set_index("Period")["Gross Margin (%)"]
                .reindex(all_months)
            )

            fig.add_scatter(
                x=all_months,
                y=margins,
                name=str(name),
                mode="lines+markers",
                connectgaps=False,
            )

    fig.update_yaxes(ticksuffix="%")

    return apply_theme(
        fig,
        title,
        height=550,
    )


def volatility_ranking(data, label_column, title):

    valid = data.dropna(
        subset=["Margin Volatility (pp)"]
    ).sort_values(
        "Margin Volatility (pp)",
        ascending=True,
    )

    fig = px.bar(
        valid,
        x="Margin Volatility (pp)",
        y=label_column,
        orientation="h",
        color_discrete_sequence=[BLUE],
        hover_data=[
            "Observed Months",
            "Weighted Margin (%)",
            "Evidence Status",
        ],
    )

    if valid.empty:

        fig.add_annotation(
            text="Insufficient monthly observations",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )

    fig.update_xaxes(
        title="Margin volatility (percentage points)"
    )

    return apply_theme(
        fig,
        title,
        height=600,
    )


def yearly_comparison(yearly):

    fig = go.Figure()

    fig.add_bar(
        x=yearly["Period"],
        y=yearly["Revenue"],
        name="Revenue",
        marker_color=BLUE,
    )

    fig.add_bar(
        x=yearly["Period"],
        y=yearly["Gross_Profit"],
        name="Gross Profit",
        marker_color=GREEN,
    )

    fig.add_bar(
        x=yearly["Period"],
        y=yearly["Total_Cost"],
        name="Manufacturing Cost",
        marker_color=RED,
    )

    fig.update_layout(barmode="group")

    return apply_theme(
        fig,
        "Yearly Financial Performance",
    )


def build_volatility_charts(tables):

    return {
        "01_monthly_margin_trend":
            monthly_margin_trend(
                tables["monthly_performance"]
            ),

        "02_monthly_margin_changes":
            monthly_margin_changes(
                tables["monthly_performance"]
            ),

        "03_product_margin_trends":
            grouped_margin_trend(
                tables["product_monthly_performance"],
                "Product Name",
                "Product Monthly Margin Trends",
            ),

        "04_division_margin_trends":
            grouped_margin_trend(
                tables["division_monthly_performance"],
                "Division",
                "Division Monthly Margin Trends",
            ),

        "05_product_volatility":
            volatility_ranking(
                tables["product_volatility"],
                "Product Name",
                "Product Margin Volatility",
            ),

        "06_division_volatility":
            volatility_ranking(
                tables["division_volatility"],
                "Division",
                "Division Margin Volatility",
            ),

        "07_yearly_financial_comparison":
            yearly_comparison(
                tables["yearly_performance"]
            ),
    }
