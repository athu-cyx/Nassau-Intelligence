import json
import math

import numpy as np
import pandas as pd
import pytest

from src.data.loader import (
    ROOT,
    load_processed_data,
)

from src.analytics.eda import (
    dataset_profile,
    build_eda_tables,
    monthly_summary,
    yearly_summary,
    product_summary,
    division_summary,
    regional_summary,
    factory_summary,
    correlation_matrix,
    outlier_summary,
)

from src.visualization.eda_charts import (
    build_eda_charts,
)


@pytest.fixture(scope="module")
def df():

    return load_processed_data()


def test_dataset_records(df):

    assert len(df) == 10194


def test_product_count(df):

    assert len(product_summary(df)) == 15


def test_division_count(df):

    assert len(division_summary(df)) == 3


def test_region_count(df):

    assert len(regional_summary(df)) == 4


def test_factory_count(df):

    assert len(factory_summary(df)) == 5


def test_month_count(df):

    assert len(monthly_summary(df)) == 24


def test_year_count(df):

    assert len(yearly_summary(df)) == 2


def test_financial_reconciliation(df):

    difference = (
        df["Sales"]
        - df["Cost"]
        - df["Gross Profit"]
    ).abs()

    assert difference.max() < 0.005


@pytest.mark.parametrize(
    "summary_function",
    [
        product_summary,
        division_summary,
        regional_summary,
        factory_summary,
        monthly_summary,
        yearly_summary,
    ],
)
def test_group_totals(df, summary_function):

    summary = summary_function(df)

    for source, calculated in [
        ("Sales", "Revenue"),
        ("Cost", "Total_Cost"),
        ("Gross Profit", "Gross_Profit"),
        ("Units", "Units"),
    ]:

        assert math.isclose(
            float(df[source].sum()),
            float(summary[calculated].sum()),
            rel_tol=0,
            abs_tol=0.01,
        )


def test_weighted_margin(df):

    summary = division_summary(df)

    expected = (
        summary["Gross_Profit"]
        / summary["Revenue"]
        * 100
    )

    assert np.allclose(
        summary["Gross Margin (%)"],
        expected,
    )


def test_revenue_contributions(df):

    summary = product_summary(df)

    assert math.isclose(
        summary["Revenue Contribution (%)"].sum(),
        100,
        abs_tol=0.0001,
    )


def test_profit_contributions(df):

    summary = product_summary(df)

    assert math.isclose(
        summary["Profit Contribution (%)"].sum(),
        100,
        abs_tol=0.0001,
    )


def test_monthly_order(df):

    monthly = monthly_summary(df)

    assert monthly["Month"].is_monotonic_increasing


def test_monthly_margin_volatility(df):

    monthly = monthly_summary(df)

    expected = monthly["Gross Margin (%)"].std(ddof=0)

    actual = dataset_profile(df)[
        "monthly_margin_std_dev_pp"
    ]

    assert math.isclose(
        actual,
        expected,
        rel_tol=0,
        abs_tol=0.000001,
    )


def test_correlation_matrix(df):

    correlation = correlation_matrix(df)

    assert correlation.shape == (7, 7)

    assert np.allclose(
        correlation.to_numpy(),
        correlation.to_numpy().T,
        equal_nan=True,
    )


def test_outlier_analysis(df):

    result = outlier_summary(df)

    assert len(result) == 4

    assert result["Potential Outliers"].ge(0).all()

    assert result["Outlier Percentage"].between(
        0, 100
    ).all()


def test_eda_table_count(df):

    assert len(build_eda_tables(df)) == 11


def test_eda_chart_count(df):

    charts = build_eda_charts(df)

    assert len(charts) == 8

    for chart in charts.values():

        assert len(chart.data) > 0


def test_eda_summary_exists():

    path = ROOT / "reports/eda/eda_summary.json"

    assert path.is_file()

    report = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert report["generated_tables"] == 11
    assert report["generated_charts"] == 8


def test_generated_tables_exist(df):

    for name, expected in build_eda_tables(df).items():

        path = (
            ROOT
            / "reports/eda/tables"
            / f"{name}.csv"
        )

        assert path.is_file()

        actual = pd.read_csv(path)

        assert len(actual) == len(expected)


def test_generated_charts_exist(df):

    for name in build_eda_charts(df):

        path = (
            ROOT
            / "reports/eda/charts"
            / f"{name}.html"
        )

        assert path.is_file()
        assert path.stat().st_size > 1000


def test_original_financial_totals(df):

    assert math.isclose(
        df["Sales"].sum(),
        141783.63,
        abs_tol=0.01,
    )

    assert math.isclose(
        df["Gross Profit"].sum(),
        93442.80,
        abs_tol=0.01,
    )

    assert math.isclose(
        df["Cost"].sum(),
        48340.83,
        abs_tol=0.01,
    )
