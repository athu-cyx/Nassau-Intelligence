import pytest
import numpy as np
import pandas as pd

from src.data.loader import load_processed_data
from src.nassau_review.analysis import checked, products


@pytest.fixture(scope="module")
def df():
    return load_processed_data()


def test_reference_records(df):
    assert len(df) == 10194


def test_product_count(df):
    assert df["Product Name"].nunique() == 15


def test_division_count(df):
    assert df["Division"].nunique() == 3


def test_revenue(df):
    assert round(df["Sales"].sum(), 2) == 141783.63


def test_profit(df):
    assert round(df["Gross Profit"].sum(), 2) == 93442.80


def test_cost(df):
    assert round(df["Cost"].sum(), 2) == 48340.83


def test_units(df):
    assert df["Units"].sum() == 38654


def test_profit_per_unit(df):
    result = df["Gross Profit"].sum() / df["Units"].sum()
    assert result == pytest.approx(2.417416, abs=0.000001)


def test_weighted_margin(df):
    result = df["Gross Profit"].sum() / df["Sales"].sum() * 100
    assert result == pytest.approx(65.9052, abs=0.0001)


def test_unique_rows(df):
    assert df["Row ID"].is_unique
    assert df["Row ID"].notna().all()


def test_valid_financial_inputs(df):
    cols = ["Sales", "Units", "Cost", "Gross Profit"]
    values = df[cols].apply(pd.to_numeric, errors="coerce")
    array = values.to_numpy(dtype=float, na_value=np.nan)
    assert np.isfinite(array).all()


def test_profit_identity(df):
    difference = df["Sales"] - df["Cost"] - df["Gross Profit"]
    assert (difference.abs() <= 0.010001).all()


def test_monthly_volatility(df):
    dates = pd.to_datetime(df["Order Date"], errors="raise")
    monthly = df.groupby(dates.dt.to_period("M"))[
        ["Sales", "Gross Profit"]
    ].sum()
    margins = monthly["Gross Profit"] / monthly["Sales"] * 100
    assert len(monthly) == 24
    assert margins.std(ddof=0) == pytest.approx(
        0.514416, abs=0.000001
    )


@pytest.mark.parametrize(
    "threshold,count,gap",
    [
        (0, 0, 0.00),
        (40, 1, 389.55),
        (50, 4, 513.88),
        (60, 6, 1477.10),
        (65, 9, 1990.74),
        (70, 12, 6142.18),
        (80, 14, 19984.10),
        (90, 15, 34162.47),
        (100, 15, 48340.83),
    ]
)
def test_risk_thresholds(df, threshold, count, gap):
    result = products(checked(df.copy()), threshold)
    assert int(result["Review"].sum()) == count
    assert float(result["Gap"].sum()) == pytest.approx(
        gap, abs=0.01, rel=0
    )
    assert (result["Gap"] >= 0).all()


def test_threshold_monotonicity(df):
    previous_count = -1
    previous_gap = -1

    for threshold in range(0, 101, 5):
        result = products(checked(df.copy()), threshold)
        count = int(result["Review"].sum())
        gap = float(result["Gap"].sum())

        assert count >= previous_count
        assert gap >= previous_gap - 0.000001

        previous_count = count
        previous_gap = gap


@pytest.mark.parametrize(
    "column,share",
    [
        ("Sales", 92.88),
        ("Gross Profit", 95.06),
    ]
)
def test_pareto(df, column, share):
    values = df.groupby("Product Name")[column].sum()
    values = values.sort_values(ascending=False)
    cumulative = values.cumsum() / values.sum() * 100

    assert cumulative.iloc[3] < 80
    assert cumulative.iloc[4] >= 80
    assert cumulative.iloc[4] == pytest.approx(
        share, abs=0.01, rel=0
    )
