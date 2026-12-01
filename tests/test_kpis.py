import math

import numpy as np
import pandas as pd
import pytest

from src.data.loader import load_processed_data

from src.analytics.kpis import (
    safe_divide,
    calculate_kpis,
    calculate_margin_volatility,
    calculate_group_kpis,
    product_kpis,
    division_kpis,
    factory_kpis,
    region_kpis,
)


@pytest.fixture(scope="module")
def df():

    return load_processed_data()


@pytest.fixture(scope="module")
def kpis(df):

    return calculate_kpis(df)


def test_total_revenue(kpis):

    assert kpis["total_revenue"] == pytest.approx(
        141783.63, abs=0.01
    )


def test_total_cost(kpis):

    assert kpis["total_cost"] == pytest.approx(
        48340.83, abs=0.01
    )


def test_gross_profit(kpis):

    assert kpis["gross_profit"] == pytest.approx(
        93442.80, abs=0.01
    )


def test_gross_margin(kpis):

    expected = 93442.80 / 141783.63 * 100

    assert kpis["gross_margin_percent"] == pytest.approx(
        expected
    )


def test_cost_ratio(kpis):

    assert (
        kpis["cost_ratio_percent"]
        + kpis["gross_margin_percent"]
    ) == pytest.approx(100)


def test_total_units(kpis):

    assert kpis["total_units"] == 38654


def test_profit_per_unit(kpis):

    assert kpis["profit_per_unit"] == pytest.approx(
        93442.80 / 38654
    )


def test_revenue_per_unit(kpis):

    assert kpis["revenue_per_unit"] == pytest.approx(
        141783.63 / 38654
    )


def test_cost_per_unit(kpis):

    assert kpis["cost_per_unit"] == pytest.approx(
        48340.83 / 38654
    )


def test_distinct_order_ids(kpis):

    assert kpis["distinct_order_ids"] == 8549


def test_product_count(kpis):

    assert kpis["products"] == 15


def test_unit_coverage(kpis):

    assert kpis["unit_data_coverage_percent"] == 100


def test_reconciliation(kpis):

    assert abs(
        kpis["financial_reconciliation_difference"]
    ) < 0.005


def test_margin_volatility(kpis):

    assert kpis["margin_volatility_pp"] == pytest.approx(
        0.514416, abs=0.00001
    )


@pytest.mark.parametrize(
    "numerator, denominator",
    [
        (10, 0),
        (10, -1),
        (10, None),
        (None, 10),
        (np.nan, 10),
        (10, np.inf),
    ],
)
def test_invalid_denominator(numerator, denominator):

    assert safe_divide(numerator, denominator) is None


def test_negative_profit_preserved():

    assert safe_divide(-20, 100, 100) == -20


def test_empty_dataset(df):

    result = calculate_kpis(df.iloc[0:0])

    assert result["total_revenue"] == 0

    assert result["gross_profit"] == 0

    assert result["gross_margin_percent"] is None

    assert result["profit_per_unit"] is None

    assert result["margin_volatility_pp"] is None


def test_missing_units(df):

    sample = df.iloc[:10].copy()

    sample.loc[
        sample.index[0],
        "Units",
    ] = pd.NA

    result = calculate_kpis(sample)

    assert result["missing_unit_records"] == 1

    assert result["profit_per_unit"] is None

    assert result["unit_data_coverage_percent"] == 90


def test_group_missing_units(df):

    sample = df.iloc[:1].copy()

    sample["Units"] = pd.NA

    result = product_kpis(sample)

    assert result["Profit per Unit"].isna().all()


@pytest.mark.parametrize(
    "group_function",
    [
        product_kpis,
        division_kpis,
        factory_kpis,
        region_kpis,
    ],
)
def test_group_financial_totals(df, group_function):

    result = group_function(df)

    assert result["Revenue"].sum() == pytest.approx(
        df["Sales"].sum()
    )

    assert result["Gross_Profit"].sum() == pytest.approx(
        df["Gross Profit"].sum()
    )

    assert result["Total_Cost"].sum() == pytest.approx(
        df["Cost"].sum()
    )

    assert result["Revenue Contribution (%)"].sum() == (
        pytest.approx(100)
    )

    assert result["Profit Contribution (%)"].sum() == (
        pytest.approx(100)
    )


def test_product_profit_ranking(df):

    result = product_kpis(df)

    top = result.loc[
        result["Profit Rank"].eq(1)
    ].iloc[0]

    assert top["Product Name"] == (
        "Wonka Bar - Scrumdiddlyumptious"
    )


def test_product_margin_ranking(df):

    result = product_kpis(df)

    top = result.loc[
        result["Margin Rank"].eq(1)
    ].iloc[0]

    assert top["Product Name"] == (
        "Everlasting Gobstopper"
    )


def test_lowest_margin_product(df):

    result = product_kpis(df)

    lowest = result.loc[
        result["Gross Margin (%)"].idxmin()
    ]

    assert lowest["Product Name"] == "Kazookles"


def test_single_month_volatility(df):

    month = df["Order Date"].dt.to_period("M")

    sample = df.loc[month.eq(month.iloc[0])]

    assert calculate_margin_volatility(sample) is None


def test_zero_total_profit(df):

    sample = df.iloc[:2].copy()

    sample["Gross Profit"] = 0.0
    sample["Cost"] = sample["Sales"]

    result = product_kpis(sample)

    assert result["Profit Contribution (%)"].isna().all()


def test_weighted_division_margin(df):

    result = division_kpis(df)

    expected = (
        result["Gross_Profit"]
        / result["Revenue"]
        * 100
    )

    assert np.allclose(
        result["Gross Margin (%)"],
        expected,
    )


def test_filtered_contribution(df):

    sample = df.loc[
        df["Division"].eq("Chocolate")
    ]

    result = product_kpis(sample)

    assert len(result) == 5

    assert result["Revenue Contribution (%)"].sum() == (
        pytest.approx(100)
    )


def test_invalid_grouping(df):

    with pytest.raises(ValueError):
        calculate_group_kpis(df, ["Invalid Column"])
