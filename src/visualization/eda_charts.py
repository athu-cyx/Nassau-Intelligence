import plotly.express as px
import plotly.graph_objects as go

from src.analytics.eda import (
    monthly_summary,
    product_summary,
    division_summary,
    regional_summary,
    correlation_matrix,
)


BACKGROUND = "#0B0D10"
CARD = "#13171D"
BLUE = "#689DFA"
GREEN = "#4BCFA0"
RED = "#F87171"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
BORDER = "#363E4B"

PALETTE = [
    BLUE,
    GREEN,
    "#A78BFA",
    "#FBBF24",
    RED,
]


def apply_theme(fig, title, height=480):

    fig.update_layout(
        title={
            "text": title,
            "x": 0.03,
            "font": {
                "size": 20,
                "color": WHITE,
            },
        },
        template="plotly_dark",
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=CARD,
        font={
            "family": "Arial, sans-serif",
            "color": WHITE,
            "size": 13,
        },
        height=height,
        margin={
            "l": 55,
            "r": 35,
            "t": 80,
            "b": 60,
        },
        legend={
            "orientation": "h",
            "y": 1.03,
            "x": 0,
            "font": {"color": MUTED},
        },
        hoverlabel={
            "bgcolor": CARD,
            "bordercolor": BORDER,
            "font_color": WHITE,
        },
    )

    fig.update_xaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER,
        automargin=True,
    )

    fig.update_yaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER,
        automargin=True,
    )

    return fig


def monthly_financial_chart(df):

    monthly = monthly_summary(df)

    fig = go.Figure()

    for column, label, color in [
        ("Revenue", "Revenue", BLUE),
        ("Gross_Profit", "Gross Profit", GREEN),
        ("Total_Cost", "Manufacturing Cost", RED),
    ]:

        fig.add_trace(
            go.Scatter(
                x=monthly["Month"],
                y=monthly[column],
                name=label,
                mode="lines+markers",
                line={
                    "color": color,
                    "width": 3,
                },
                marker={"size": 6},
                hovertemplate=(
                    "%{x}<br>%{y:,.2f}"
                    "<extra>%{fullData.name}</extra>"
                ),
            )
        )

    return apply_theme(
        fig,
        "Monthly Financial Performance",
    )


def monthly_margin_chart(df):

    monthly = monthly_summary(df)

    fig = px.line(
        monthly,
        x="Month",
        y="Gross Margin (%)",
        markers=True,
        color_discrete_sequence=[GREEN],
    )

    fig.update_traces(
        line_width=3,
        hovertemplate=(
            "%{x}<br>Margin: %{y:.2f}%<extra></extra>"
        ),
    )

    fig.update_yaxes(
        ticksuffix="%",
    )

    return apply_theme(
        fig,
        "Monthly Gross Margin Trend",
    )


def product_revenue_chart(df):

    products = product_summary(df)

    products = products.sort_values(
        "Revenue",
        ascending=True,
    )

    fig = px.bar(
        products,
        x="Revenue",
        y="Product Name",
        orientation="h",
        color="Division",
        color_discrete_sequence=PALETTE,
        hover_data=[
            "Gross_Profit",
            "Gross Margin (%)",
            "Records",
        ],
    )

    return apply_theme(
        fig,
        "Revenue Distribution Across Products",
        height=700,
    )


def division_comparison_chart(df):

    division = division_summary(df)

    fig = go.Figure()

    fig.add_bar(
        x=division["Division"],
        y=division["Revenue"],
        name="Revenue",
        marker_color=BLUE,
    )

    fig.add_bar(
        x=division["Division"],
        y=division["Gross_Profit"],
        name="Gross Profit",
        marker_color=GREEN,
    )

    fig.update_layout(
        barmode="group",
    )

    return apply_theme(
        fig,
        "Division Revenue vs Gross Profit",
    )


def sales_distribution_chart(df):

    fig = px.histogram(
        df,
        x="Sales",
        nbins=40,
        color_discrete_sequence=[BLUE],
        marginal="box",
    )

    fig.update_traces(
        opacity=0.85,
        selector={"type": "histogram"},
    )

    return apply_theme(
        fig,
        "Order-Line Sales Distribution",
    )


def cost_sales_scatter_chart(df):

    fields = ["Division","Product Name","Sales","Cost","Gross Profit","Units","Gross Margin (%)"]
    points = df.groupby(fields,dropna=False,observed=True).size().reset_index(name="Lines")
    fig = px.scatter(
        points, x="Sales", y="Cost", color="Division",
        hover_name="Product Name", hover_data=["Lines","Gross Profit","Units","Gross Margin (%)"],
        opacity=.75, color_discrete_sequence=PALETTE, render_mode="svg",
    )

    return apply_theme(
        fig,
        "Manufacturing Cost vs Sales",
        height=550,
    )


def correlation_heatmap(df):

    correlation = correlation_matrix(df)

    fig = go.Figure(
        go.Heatmap(
            z=correlation.to_numpy(),
            x=correlation.columns,
            y=correlation.index,
            zmin=-1,
            zmax=1,
            colorscale=[
                [0, "#B91C1C"],
                [0.5, CARD],
                [1, GREEN],
            ],
            text=correlation.round(2).to_numpy(),
            texttemplate="%{text:.2f}",
            hovertemplate=(
                "%{y}<br>%{x}<br>"
                "Correlation: %{z:.3f}<extra></extra>"
            ),
        )
    )

    return apply_theme(
        fig,
        "Financial Correlation Matrix",
        height=620,
    )


def regional_performance_chart(df):

    regional = regional_summary(df)

    fig = go.Figure()

    fig.add_bar(
        x=regional["Region"],
        y=regional["Revenue"],
        name="Revenue",
        marker_color=BLUE,
    )

    fig.add_bar(
        x=regional["Region"],
        y=regional["Gross_Profit"],
        name="Gross Profit",
        marker_color=GREEN,
    )

    fig.update_layout(
        barmode="group",
    )

    return apply_theme(
        fig,
        "Regional Financial Performance",
    )


def build_eda_charts(df):

    return {
        "01_monthly_financial_performance":
            monthly_financial_chart(df),

        "02_monthly_margin_trend":
            monthly_margin_chart(df),

        "03_product_revenue_distribution":
            product_revenue_chart(df),

        "04_division_performance":
            division_comparison_chart(df),

        "05_sales_distribution":
            sales_distribution_chart(df),

        "06_cost_sales_scatter":
            cost_sales_scatter_chart(df),

        "07_financial_correlation":
            correlation_heatmap(df),

        "08_regional_performance":
            regional_performance_chart(df),
    }
