import json

import numpy as np
import pandas as pd
import pytest

from src.data.loader import ROOT, load_processed_data

from src.analytics.geography import (
    load_factory_locations,
    analyze_geography,
    factory_performance,
    region_performance,
    state_performance,
    concentration_metrics,
)

from src.visualization.geography_charts import (
    build_geography_charts,
)


@pytest.fixture(scope="module")
def df():
    return load_processed_data()


@pytest.fixture(scope="module")
def analysis(df):
    return analyze_geography(df)


def test_factory_coordinates():

    locations = load_factory_locations()

    assert len(locations) == 5

    assert locations["Factory"].is_unique

    assert locations["Latitude"].between(-90, 90).all()

    assert locations["Longitude"].between(-180, 180).all()


@pytest.mark.parametrize(
    "key, expected",
    [
        ("factory_performance", 5),
        ("region_performance", 4),
        ("state_performance", 59),
        ("country_performance", 2),
    ],
)
def test_location_counts(analysis, key, expected):

    tables, _ = analysis

    assert len(tables[key]) == expected


@pytest.mark.parametrize(
    "key",
    [
        "factory_performance",
        "region_performance",
        "state_performance",
        "country_performance",
    ],
)
def test_financial_reconciliation(df, analysis, key):

    tables, _ = analysis

    table = tables[key]

    for source, target in [
        ("Sales", "Revenue"),
        ("Cost", "Total_Cost"),
        ("Gross Profit", "Gross_Profit"),
        ("Units", "Units"),
    ]:

        assert table[target].sum() == pytest.approx(
            df[source].sum()
        )


@pytest.mark.parametrize(
    "key",
    [
        "factory_performance",
        "region_performance",
        "state_performance",
        "country_performance",
    ],
)
def test_contribution_totals(analysis, key):

    tables, _ = analysis

    table = tables[key]

    assert table["Revenue Contribution (%)"].sum() == (
        pytest.approx(100)
    )

    assert table["Profit Contribution (%)"].sum() == (
        pytest.approx(100)
    )


@pytest.mark.parametrize(
    "key",
    [
        "factory_performance",
        "region_performance",
        "state_performance",
        "country_performance",
    ],
)
def test_weighted_margin(analysis, key):

    tables, _ = analysis

    table = tables[key]

    expected = (
        table["Gross_Profit"]
        / table["Revenue"]
        * 100
    )

    assert np.allclose(
        table["Gross Margin (%)"],
        expected,
    )


def test_all_factories_mapped(analysis):

    tables, summary = analysis

    factories = tables["factory_performance"]

    assert factories["Location Available"].all()

    assert summary["mapped_factories"] == 5

    assert summary["unmapped_order_lines"] == 0


def test_factory_product_count(analysis):

    tables, _ = analysis

    assert tables[
        "factory_performance"
    ]["Product Count"].sum() == 15


def test_highest_revenue_region(analysis):

    _, summary = analysis

    assert summary["highest_revenue_region"]["name"] == (
        "Pacific"
    )


def test_highest_profit_region(analysis):

    _, summary = analysis

    assert summary["highest_profit_region"]["name"] == (
        "Pacific"
    )


def test_highest_revenue_state(analysis):

    _, summary = analysis

    assert summary[
        "highest_revenue_state"
    ]["name"].startswith("California,")


def test_state_country_uniqueness(analysis):

    tables, _ = analysis

    states = tables["state_performance"]

    assert not states.duplicated(
        ["Country/Region", "State/Province"]
    ).any()


def test_dependency_threshold(df):

    regions = region_performance(
        df,
        dependency_threshold=20,
    )

    expected = (
        regions["Revenue Contribution (%)"].ge(20)
    )

    assert (
        regions["Revenue Dependency Flag"] == expected
    ).all()


@pytest.mark.parametrize(
    "threshold",
    [0, -1, 101, float("nan"), float("inf")],
)
def test_invalid_threshold(df, threshold):

    with pytest.raises(ValueError):

        analyze_geography(
            df,
            dependency_threshold=threshold,
        )


def test_concentration_index():

    data = pd.DataFrame({
        "Revenue Contribution (%)": [
            50.0, 30.0, 20.0
        ]
    })

    result = concentration_metrics(
        data,
        "Synthetic",
    )

    assert result[
        "Locations Required for 80% Revenue"
    ] == 2

    assert result["Revenue HHI"] == pytest.approx(
        3800
    )

    assert result[
        "Top 3 Revenue Share (%)"
    ] == pytest.approx(100)


def test_concentration_report(analysis):

    tables, _ = analysis

    result = tables[
        "geographical_concentration"
    ]

    assert len(result) == 4

    assert result["Revenue HHI"].between(
        0, 10000
    ).all()


def test_filtered_region(df):

    sample = df.loc[
        df["Region"].eq("Pacific")
    ]

    regions = region_performance(sample)

    assert len(regions) == 1

    assert regions.iloc[0][
        "Revenue Contribution (%)"
    ] == pytest.approx(100)

    assert regions.iloc[0][
        "Margin Gap (pp)"
    ] == pytest.approx(0, abs=1e-8)


def test_unknown_factory_preserved(df):

    sample = df.iloc[:1].copy()

    sample["Factory"] = "Unknown Factory"

    result = factory_performance(sample)

    assert len(result) == 1

    assert not result.iloc[0]["Location Available"]

    assert result.iloc[0]["Revenue"] == (
        pytest.approx(sample["Sales"].sum())
    )


def test_empty_dataset(df):

    tables, summary = analyze_geography(
        df.iloc[0:0]
    )

    assert tables["factory_performance"].empty

    assert tables["region_performance"].empty

    assert tables["state_performance"].empty

    assert summary["total_factories"] == 0

    assert summary["highest_revenue_region"] is None


def test_charts(analysis):

    tables, _ = analysis

    charts = build_geography_charts(tables)

    assert len(charts) == 7

    for figure in charts.values():

        assert (
            len(figure.data) > 0
            or len(figure.layout.annotations) > 0
        )


def test_factory_map_coordinates(analysis):

    tables, _ = analysis

    charts = build_geography_charts(tables)

    trace = charts["01_factory_map"].data[0]

    factories = tables["factory_performance"]

    assert len(trace.lat) == 5

    assert np.allclose(
        trace.lat,
        factories["Latitude"],
    )

    assert np.allclose(
        trace.lon,
        factories["Longitude"],
    )


def test_generated_reports():

    output = ROOT / "reports/geography"

    path = output / "geography_summary.json"

    assert path.is_file()

    summary = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert summary["generated_tables"] == 5

    assert summary["generated_charts"] == 7

    assert len(list(
        (output / "tables").glob("*.csv")
    )) == 5

    assert len(list(
        (output / "charts").glob("*.html")
    )) == 7
