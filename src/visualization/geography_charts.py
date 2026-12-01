import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from src.visualization.eda_charts import (
    apply_theme,
    BLUE,
    GREEN,
    RED,
    CARD,
    BORDER,
)


def financial_comparison(table, label_column, title):

    fig = go.Figure()

    for column, name, color in [
        ("Revenue", "Revenue", BLUE),
        ("Gross_Profit", "Gross Profit", GREEN),
        ("Total_Cost", "Manufacturing Cost", RED),
    ]:

        fig.add_bar(
            x=table[label_column],
            y=table[column],
            name=name,
            marker_color=color,
            hovertemplate=(
                "%{x}<br>%{y:,.2f}"
                "<extra>%{fullData.name}</extra>"
            ),
        )

    fig.update_layout(barmode="group")

    return apply_theme(
        fig,
        title,
        height=500,
    )


def factory_location_map(factories):

    mapped = factories.loc[
        factories["Location Available"]
    ].copy()

    fig = go.Figure()

    if mapped.empty:

        fig.add_annotation(
            text="No mapped factories in selected data",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )

    else:

        maximum = float(mapped["Revenue"].max())

        sizes = (
            12 + 30 * np.sqrt(mapped["Revenue"] / maximum)
            if maximum > 0
            else [12] * len(mapped)
        )

        fig.add_trace(
            go.Scattergeo(
                lat=mapped["Latitude"],
                lon=mapped["Longitude"],
                text=mapped["Factory"],
                mode="markers",
                marker={
                    "size": sizes,
                    "color": mapped["Gross Margin (%)"],
                    "colorscale": "RdYlGn",
                    "showscale": True,
                    "colorbar": {
                        "title": "Margin %",
                    },
                    "line": {
                        "width": 1.5,
                        "color": "#FFFFFF",
                    },
                },
                customdata=mapped[
                    [
                        "Revenue",
                        "Gross_Profit",
                        "Gross Margin (%)",
                        "Product Count",
                    ]
                ].to_numpy(),
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "Revenue: %{customdata[0]:,.2f}<br>"
                    "Gross Profit: %{customdata[1]:,.2f}<br>"
                    "Margin: %{customdata[2]:.2f}%<br>"
                    "Products: %{customdata[3]}"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_geos(
        scope="north america",
        projection_type="mercator",
        showland=True,
        landcolor="#202630",
        showocean=True,
        oceancolor="#0B0D10",
        showcountries=True,
        countrycolor=BORDER,
        showsubunits=True,
        subunitcolor=BORDER,
        bgcolor=CARD,
    )

    return apply_theme(
        fig,
        "Factory Locations and Financial Performance",
        height=600,
    )


def regional_margin_chart(regions):

    data = regions.sort_values(
        "Gross Margin (%)",
        ascending=True,
    )

    colors = [
        RED if flag else GREEN
        for flag in data["Margin Review Flag"]
    ]

    fig = go.Figure(
        go.Bar(
            x=data["Gross Margin (%)"],
            y=data["Region"],
            orientation="h",
            marker_color=colors,
            hovertemplate=(
                "%{y}<br>Margin: %{x:.2f}%<extra></extra>"
            ),
        )
    )

    fig.update_xaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Regional Gross Margin Comparison",
    )


def state_revenue_chart(states, top_n=15):

    data = (
        states.nlargest(top_n, "Revenue")
        .sort_values("Revenue")
    )

    fig = px.bar(
        data,
        x="Revenue",
        y="Location",
        color="Country/Region",
        orientation="h",
        hover_data=[
            "Gross_Profit",
            "Gross Margin (%)",
            "Revenue Contribution (%)",
            "Revenue Dependency Flag",
        ],
        color_discrete_sequence=[
            BLUE,
            GREEN,
            "#A78BFA",
        ],
    )

    return apply_theme(
        fig,
        "Leading States and Provinces by Revenue",
        height=650,
    )


def regional_dependency_chart(regions):

    fig = go.Figure()

    for column, label, color in [
        (
            "Revenue Contribution (%)",
            "Revenue Share",
            BLUE,
        ),
        (
            "Profit Contribution (%)",
            "Profit Share",
            GREEN,
        ),
    ]:

        fig.add_bar(
            x=regions["Region"],
            y=regions[column],
            name=label,
            marker_color=color,
        )

    fig.update_layout(barmode="group")
    fig.update_yaxes(ticksuffix="%")

    return apply_theme(
        fig,
        "Regional Financial Dependency",
    )


def build_geography_charts(tables):

    return {
        "01_factory_map":
            factory_location_map(
                tables["factory_performance"]
            ),

        "02_factory_financial_performance":
            financial_comparison(
                tables["factory_performance"],
                "Factory",
                "Factory Financial Performance",
            ),

        "03_regional_financial_performance":
            financial_comparison(
                tables["region_performance"],
                "Region",
                "Regional Financial Performance",
            ),

        "04_regional_margin_comparison":
            regional_margin_chart(
                tables["region_performance"]
            ),

        "05_state_revenue_ranking":
            state_revenue_chart(
                tables["state_performance"]
            ),

        "06_regional_dependency":
            regional_dependency_chart(
                tables["region_performance"]
            ),

        "07_country_financial_performance":
            financial_comparison(
                tables["country_performance"],
                "Country/Region",
                "Country Financial Performance",
            ),
    }
