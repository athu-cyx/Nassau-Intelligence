import plotly.graph_objects as go

from plotly.subplots import make_subplots

from src.visualization.eda_charts import (
    apply_theme,
    BLUE,
    GREEN,
    MUTED,
)


def pareto_chart(table, metric_label, threshold=80):

    fig = make_subplots(
        specs=[[{"secondary_y": True}]]
    )

    if (
        table.empty
        or table[
            "Individual Contribution (%)"
        ].isna().all()
    ):

        fig.add_annotation(
            text="Concentration analysis unavailable",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )

        return apply_theme(
            fig,
            f"{metric_label} Pareto Analysis",
        )

    colors = [
        BLUE if selected else "#475569"
        for selected in table["Core Contributor"]
    ]

    fig.add_trace(
        go.Bar(
            x=table["Product Name"],
            y=table["Individual Contribution (%)"],
            name="Individual contribution",
            marker_color=colors,
            hovertemplate=(
                "%{x}<br>Contribution: %{y:.2f}%"
                "<extra></extra>"
            ),
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=table["Product Name"],
            y=table["Cumulative Contribution (%)"],
            name="Cumulative contribution",
            mode="lines+markers",
            line={
                "color": GREEN,
                "width": 3,
            },
            marker={"size": 7},
            hovertemplate=(
                "%{x}<br>Cumulative: %{y:.2f}%"
                "<extra></extra>"
            ),
        ),
        secondary_y=True,
    )

    fig.add_shape(
        type="line",
        xref="paper",
        yref="y2",
        x0=0,
        x1=1,
        y0=threshold,
        y1=threshold,
        line={
            "color": "#FBBF24",
            "dash": "dash",
            "width": 2,
        },
    )

    fig.add_annotation(
        xref="paper",
        yref="y2",
        x=0,
        y=threshold,
        text=f"{threshold:g}% threshold",
        showarrow=False,
        yshift=12,
        font={"color": "#FBBF24"},
    )

    fig.update_yaxes(
        title_text="Individual share",
        ticksuffix="%",
        range=[0, 100],
        secondary_y=False,
    )

    fig.update_yaxes(
        title_text="Cumulative share",
        ticksuffix="%",
        range=[0, 105],
        showgrid=False,
        secondary_y=True,
    )

    fig.update_xaxes(
        tickangle=-35,
        automargin=True,
        categoryorder="array",
        categoryarray=table["Product Name"].tolist(),
    )

    return apply_theme(
        fig,
        f"{metric_label} Pareto Analysis",
        height=650,
    )


def top_product_dependency_chart(summary):

    fig = go.Figure()

    for key, label, color in [
        ("revenue", "Revenue", BLUE),
        ("profit", "Gross Profit", GREEN),
    ]:

        values = summary[key]

        fig.add_bar(
            x=["Top 1", "Top 3", "Top 5"],
            y=[
                values["top_1_contribution_percent"],
                values["top_3_contribution_percent"],
                values["top_5_contribution_percent"],
            ],
            name=label,
            marker_color=color,
            hovertemplate=(
                "%{x}<br>%{y:.2f}%"
                "<extra>%{fullData.name}</extra>"
            ),
        )

    fig.update_layout(barmode="group")
    fig.update_yaxes(
        ticksuffix="%",
        range=[0, 105],
    )

    return apply_theme(
        fig,
        "Top Product Dependency",
    )


def core_portfolio_chart(summary):

    fig = go.Figure()

    for key, label, color in [
        ("revenue", "Revenue", BLUE),
        ("profit", "Gross Profit", GREEN),
    ]:

        values = summary[key]

        fig.add_bar(
            x=[
                "Core products share",
                "Core financial contribution",
            ],
            y=[
                values["required_products_percent"],
                values["core_contribution_percent"],
            ],
            name=label,
            marker_color=color,
        )

    fig.update_layout(barmode="group")

    fig.update_yaxes(
        ticksuffix="%",
        range=[0, 105],
    )

    return apply_theme(
        fig,
        "Portfolio Size vs Financial Contribution",
    )


def build_pareto_charts(
    revenue,
    profit,
    summary,
):

    return {
        "01_revenue_pareto":
            pareto_chart(
                revenue,
                "Revenue",
                summary["revenue"]["threshold_percent"],
            ),

        "02_profit_pareto":
            pareto_chart(
                profit,
                "Gross Profit",
                summary["profit"]["threshold_percent"],
            ),

        "03_top_product_dependency":
            top_product_dependency_chart(summary),

        "04_core_portfolio_concentration":
            core_portfolio_chart(summary),
    }
