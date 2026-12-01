import json

import numpy as np
import pandas as pd
import pytest

from src.data.loader import ROOT, load_processed_data

from src.analytics.volatility import (
    period_performance,
    monthly_performance,
    yearly_performance,
    summarize_margin_history,
    analyze_volatility,
)

from src.visualization.volatility_charts import (
    build_volatility_charts,
)


@pytest.fixture(scope="module")
def df():
    return load_processed_data()


@pytest.fixture(scope="module")
def analysis(df):
    return analyze_volatility(df)


def test_month_count(analysis):

    tables, _ = analysis

    assert len(tables["monthly_performance"]) == 24


def test_year_count(analysis):

    tables, _ = analysis

    assert len(tables["yearly_performance"]) == 2


def test_product_count(analysis):

    tables, _ = analysis

    assert len(tables["product_volatility"]) == 15


def test_division_count(analysis):

    tables, _ = analysis

    assert len(tables["division_volatility"]) == 3


@pytest.mark.parametrize(
    "name",
    [
        "monthly_performance",
        "yearly_performance",
        "product_monthly_performance",
        "division_monthly_performance",
    ],
)
def test_financial_reconciliation(df, analysis, name):

    tables, _ = analysis

    table = tables[name]

    for source, target in [
        ("Sales", "Revenue"),
        ("Cost", "Total_Cost"),
        ("Gross Profit", "Gross_Profit"),
        ("Units", "Units"),
    ]:

        assert table[target].sum() == pytest.approx(
            df[source].sum()
        )


def test_weighted_margin(analysis):

    tables, _ = analysis

    monthly = tables["monthly_performance"]

    expected = (
        monthly["Gross_Profit"]
        / monthly["Revenue"]
        * 100
    )

    assert np.allclose(
        monthly["Gross Margin (%)"],
        expected,
    )


def test_actual_volatility(analysis):

    _, summary = analysis

    assert summary["Margin Volatility (pp)"] == (
        pytest.approx(
            0.514416,
            abs=0.00001,
        )
    )


def test_actual_minimum_margin(analysis):

    _, summary = analysis

    assert summary["Minimum Margin (%)"] == (
        pytest.approx(
            64.537921,
            abs=0.00001,
        )
    )


def test_actual_maximum_margin(analysis):

    _, summary = analysis

    assert summary["Maximum Margin (%)"] == (
        pytest.approx(
            66.745292,
            abs=0.00001,
        )
    )


def test_monthly_margin_change(analysis):

    tables, _ = analysis

    monthly = tables["monthly_performance"]

    expected = monthly["Gross Margin (%)"].diff()

    assert np.allclose(
        monthly["Margin Change (pp)"],
        expected,
        equal_nan=True,
    )


def test_monthly_revenue_growth(analysis):

    tables, _ = analysis

    monthly = tables["monthly_performance"]

    expected = (
        monthly["Revenue"].pct_change() * 100
    )

    assert np.allclose(
        monthly["Revenue Growth (%)"],
        expected,
        equal_nan=True,
    )


def test_yearly_growth(analysis):

    tables, _ = analysis

    yearly = tables["yearly_performance"]

    expected = (
        yearly.iloc[1]["Revenue"]
        / yearly.iloc[0]["Revenue"]
        - 1
    ) * 100

    assert yearly.iloc[1][
        "Revenue Growth (%)"
    ] == pytest.approx(expected)


def test_yearly_profit_growth(analysis):

    tables, _ = analysis

    yearly = tables["yearly_performance"]

    expected = (
        yearly.iloc[1]["Gross_Profit"]
        / yearly.iloc[0]["Gross_Profit"]
        - 1
    ) * 100

    assert yearly.iloc[1][
        "Gross Profit Growth (%)"
    ] == pytest.approx(expected)


def test_product_volatility_calculations(analysis):

    tables, _ = analysis

    monthly = tables["product_monthly_performance"]

    products = tables["product_volatility"]

    for _, row in products.iterrows():

        values = monthly.loc[
            monthly["Product ID"].eq(row["Product ID"]),
            "Gross Margin (%)",
        ].dropna()

        if len(values) >= 2:

            assert row["Margin Volatility (pp)"] == (
                pytest.approx(values.std(ddof=0))
            )

        else:

            assert pd.isna(
                row["Margin Volatility (pp)"]
            )


def test_division_volatility_calculations(analysis):

    tables, _ = analysis

    monthly = tables["division_monthly_performance"]

    for _, row in tables[
        "division_volatility"
    ].iterrows():

        values = monthly.loc[
            monthly["Division"].eq(row["Division"]),
            "Gross Margin (%)",
        ]

        assert row["Margin Volatility (pp)"] == (
            pytest.approx(values.std(ddof=0))
        )


def synthetic_data(months, profits):

    count = len(months)

    return pd.DataFrame(
        {
            "Order Date": pd.to_datetime(months),
            "Sales": [100.0] * count,
            "Gross Profit": profits,
            "Cost": [100.0 - p for p in profits],
            "Units": [10] * count,
            "Row ID": list(range(count)),
            "Product ID": ["TEST"] * count,
            "Product Name": ["Test Product"] * count,
            "Division": ["Test Division"] * count,
        }
    )


def test_constant_margin():

    data = synthetic_data(
        ["2024-01-01", "2024-02-01"],
        [50.0, 50.0],
    )

    monthly = monthly_performance(data)

    result = summarize_margin_history(monthly)

    assert result["Margin Volatility (pp)"] == 0

    assert result["Stability Status"] == (
        "Constant observed margin"
    )


def test_known_volatility():

    data = synthetic_data(
        ["2024-01-01", "2024-02-01"],
        [40.0, 60.0],
    )

    result = summarize_margin_history(
        monthly_performance(data)
    )

    assert result["Margin Volatility (pp)"] == (
        pytest.approx(10)
    )


def test_missing_month():

    data = synthetic_data(
        ["2024-01-01", "2024-03-01"],
        [40.0, 60.0],
    )

    monthly = monthly_performance(data)

    assert len(monthly) == 2

    assert pd.isna(
        monthly.iloc[1]["Margin Change (pp)"]
    )

    assert pd.isna(
        monthly.iloc[1]["Revenue Growth (%)"]
    )

    result = summarize_margin_history(monthly)

    assert result["Observed Months"] == 2

    assert result["Month Coverage (%)"] == (
        pytest.approx(200 / 3)
    )


def test_single_month():

    data = synthetic_data(
        ["2024-01-01"],
        [50.0],
    )

    result = summarize_margin_history(
        monthly_performance(data)
    )

    assert result["Margin Volatility (pp)"] is None

    assert result["Stability Status"] == "Unavailable"


def test_negative_previous_profit():

    data = synthetic_data(
        ["2024-01-01", "2024-02-01"],
        [-10.0, 20.0],
    )

    monthly = monthly_performance(data)

    assert monthly.iloc[0]["Gross_Profit"] == -10

    assert pd.isna(
        monthly.iloc[1]["Gross Profit Growth (%)"]
    )


def test_empty_dataset(df):

    tables, summary = analyze_volatility(
        df.iloc[0:0]
    )

    assert tables["monthly_performance"].empty

    assert tables["product_volatility"].empty

    assert summary["Observed Months"] == 0

    assert summary["Margin Volatility (pp)"] is None


def test_invalid_frequency(df):

    with pytest.raises(ValueError):

        period_performance(
            df,
            frequency="INVALID",
        )


def test_filtered_division(df):

    sample = df.loc[
        df["Division"].eq("Chocolate")
    ]

    tables, summary = analyze_volatility(sample)

    assert summary["Products Analyzed"] == 5

    assert summary["Divisions Analyzed"] == 1

    assert tables[
        "monthly_performance"
    ]["Revenue"].sum() == pytest.approx(
        sample["Sales"].sum()
    )


def test_charts(analysis):

    tables, _ = analysis

    charts = build_volatility_charts(tables)

    assert len(charts) == 7

    for figure in charts.values():

        assert (
            len(figure.data) > 0
            or len(figure.layout.annotations) > 0
        )


def test_generated_reports():

    output = ROOT / "reports/volatility"

    report = output / "volatility_summary.json"

    assert report.is_file()

    summary = json.loads(
        report.read_text(encoding="utf-8")
    )

    assert summary["generated_tables"] == 6

    assert summary["generated_charts"] == 7

    assert len(list(
        (output / "tables").glob("*.csv")
    )) == 6

    assert len(list(
        (output / "charts").glob("*.html")
    )) == 7
