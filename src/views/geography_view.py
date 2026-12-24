import streamlit as st

from src.analytics.geography import analyze_geography

from src.visualization.geography_charts import (
    offline_factory_map,
    financial_comparison,
    regional_margin_chart,
    state_revenue_chart,
    regional_dependency_chart,
)

from src.ui.components import render_chart

from src.ui.analytics_panels import (
    metric_grid,
    chart_pair,
    export_table,
)


def render_geography(df, filters):

    st.caption(
        "Explore mapped factory performance and "
        "customer-location financial dependency."
    )

    threshold = st.slider(
        "Geographical dependency threshold (%)",
        min_value=5,
        max_value=100,
        value=20,
        step=5,
        key="geography_threshold",
    )

    tables, summary = analyze_geography(
        df,
        dependency_threshold=threshold,
    )

    factories = tables["factory_performance"]
    regions = tables["region_performance"]
    states = tables["state_performance"]
    countries = tables["country_performance"]

    from src.ui.card_plots import card_plots
    plots = card_plots(df, "geography_view", filters.margin_threshold)
    metric_grid(
        [
            (
                "Mapped Factories",
                summary["mapped_factories"],
                0, "",
            ),
            (
                "Regions",
                summary["total_regions"],
                0, "",
            ),
            (
                "States / Provinces",
                summary["total_states"],
                0, "",
            ),
            (
                "Countries",
                summary["total_countries"],
                0, "",
            ),
        ],
        "ni_primary", plots=plots[:4],
    )

    st.subheader("Factory network")

    render_chart(
        offline_factory_map(factories),
        "geography_factory_map",
    )

    st.caption(
        "Marker size represents revenue. Color represents "
        "gross margin. Coordinates come from reference data. Simplified state outlines from the US Census Bureau, Geography Division (2009)."
    )

    chart_pair(
        financial_comparison(
            factories,
            "Factory",
            "Factory Financial Performance",
        ),
        financial_comparison(
            regions,
            "Region",
            "Regional Financial Performance",
        ),
        "geography_financial",
        height=500,
    )

    chart_pair(
        regional_margin_chart(regions),
        regional_dependency_chart(regions),
        "geography_regional",
        height=450,
    )

    render_chart(
        state_revenue_chart(states),
        "geography_states",
    )

    render_chart(
        financial_comparison(
            countries,
            "Country/Region",
            "Country Financial Performance",
        ),
        "geography_countries",
    )

    common = [
        "Revenue",
        "Gross_Profit",
        "Gross Margin (%)",
        "Revenue Contribution (%)",
        "Profit Contribution (%)",
        "Revenue Dependency Flag",
        "Margin Review Flag",
    ]

    export_table(
        factories,
        "Factory financial performance",
        "factory_performance",
        ["Factory", "Product Count"] + common,
    )

    export_table(
        regions,
        "Regional financial performance",
        "regional_performance",
        ["Region"] + common,
    )

    export_table(
        states,
        "State and province financial performance",
        "state_performance",
        ["Location"] + common,
    )

    export_table(
        countries,
        "Country financial performance",
        "country_performance",
        ["Country/Region"] + common,
    )

    export_table(
        tables["geographical_concentration"],
        "Geographical concentration indicators",
        "geography_concentration",
    )

    st.warning(
        "Factory metrics represent mapped product activity, "
        "not independently measured factory operating costs. "
        "Shipping anomalies prevent delivery-efficiency claims."
    )