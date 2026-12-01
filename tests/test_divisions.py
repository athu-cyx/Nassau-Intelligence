import json

import numpy as np
import pytest

from src.data.loader import (
    ROOT,
    load_processed_data,
)

from src.analytics.divisions import (
    analyze_divisions,
    division_margin_distribution,
    division_monthly_performance,
    division_analysis_summary,
)

from src.visualization.division_charts import (
    build_division_charts,
)


@pytest.fixture(scope="module")
def df():
    return load_processed_data()


@pytest.fixture(scope="module")
def divisions(df):
    return analyze_divisions(df)


def test_division_count(divisions):
    assert len(divisions) == 3


def test_division_names(divisions):

    assert set(divisions["Division"]) == {
        "Chocolate",
        "Sugar",
        "Other",
    }


@pytest.mark.parametrize(
    "source, calculated",
    [
        ("Sales", "Revenue"),
        ("Gross Profit", "Gross_Profit"),
        ("Cost", "Total_Cost"),
        ("Units", "Units"),
    ],
)
def test_financial_reconciliation(
    df, divisions, source, calculated
):

    assert divisions[calculated].sum() == (
        pytest.approx(df[source].sum())
    )


def test_weighted_margin(divisions):

    expected = (
        divisions["Gross_Profit"]
        / divisions["Revenue"]
        * 100
    )

    assert np.allclose(
        divisions["Gross Margin (%)"],
        expected,
    )


def test_average_transaction_margin(df, divisions):

    for _, row in divisions.iterrows():

        sample = df.loc[
            df["Division"].eq(row["Division"])
        ]

        expected = (
            sample["Gross Profit"] / sample["Sales"] * 100
        ).mean()

        assert row["Average Transaction Margin (%)"] == (
            pytest.approx(expected)
        )


def test_average_product_margin(df, divisions):

    products = division_margin_distribution(df)

    for _, row in divisions.iterrows():

        expected = products.loc[
            products["Division"].eq(row["Division"]),
            "Gross Margin (%)",
        ].mean()

        assert row["Average Product Margin (%)"] == (
            pytest.approx(expected)
        )


def test_revenue_contribution(divisions):

    assert divisions[
        "Revenue Contribution (%)"
    ].sum() == pytest.approx(100)


def test_profit_contribution(divisions):

    assert divisions[
        "Profit Contribution (%)"
    ].sum() == pytest.approx(100)


def test_contribution_gap(divisions):

    assert divisions[
        "Contribution Gap (pp)"
    ].sum() == pytest.approx(0, abs=1e-8)


def test_margin_gap(df, divisions):

    portfolio_margin = (
        df["Gross Profit"].sum()
        / df["Sales"].sum()
        * 100
    )

    expected = (
        divisions["Gross Margin (%)"]
        - portfolio_margin
    )

    assert np.allclose(
        divisions["Margin Gap (pp)"],
        expected,
    )


def test_financial_efficiency(df, divisions):

    portfolio_margin = (
        df["Gross Profit"].sum()
        / df["Sales"].sum()
        * 100
    )

    expected = (
        divisions["Gross Margin (%)"]
        / portfolio_margin
    )

    assert np.allclose(
        divisions["Financial Efficiency Index"],
        expected,
    )


def test_highest_profit_division(divisions):

    row = divisions.loc[
        divisions["Gross_Profit"].idxmax()
    ]

    assert row["Division"] == "Chocolate"


def test_highest_margin_division(divisions):

    row = divisions.loc[
        divisions["Gross Margin (%)"].idxmax()
    ]

    assert row["Division"] == "Chocolate"


def test_lowest_margin_division(divisions):

    row = divisions.loc[
        divisions["Gross Margin (%)"].idxmin()
    ]

    assert row["Division"] == "Other"


def test_margin_risk_flags(divisions):

    actual = set(
        divisions.loc[
            divisions["Structural Margin Risk Flag"],
            "Division",
        ]
    )

    assert actual == {"Other"}


def test_product_distribution(df):

    result = division_margin_distribution(df)

    assert len(result) == 15

    assert result["Product ID"].is_unique


def test_product_counts(divisions):

    assert divisions["Product Count"].sum() == 15


def test_monthly_revenue_reconciliation(df):

    result = division_monthly_performance(df)

    assert result["Revenue"].sum() == (
        pytest.approx(df["Sales"].sum())
    )


def test_monthly_profit_reconciliation(df):

    result = division_monthly_performance(df)

    assert result["Gross_Profit"].sum() == (
        pytest.approx(df["Gross Profit"].sum())
    )


def test_recommendations(divisions):

    assert divisions[
        "Recommended Action"
    ].str.len().gt(0).all()


def test_filtered_division(df):

    sample = df.loc[
        df["Division"].eq("Chocolate")
    ]

    result = analyze_divisions(sample)

    assert len(result) == 1

    assert result.iloc[0][
        "Financial Efficiency Index"
    ] == pytest.approx(1)

    assert not result.iloc[0][
        "Structural Margin Risk Flag"
    ]


def test_empty_dataset(df):

    result = analyze_divisions(df.iloc[0:0])

    assert result.empty


def test_negative_profit(df):

    sample = df.iloc[:1].copy()

    sample["Gross Profit"] = -10.0
    sample["Cost"] = sample["Sales"] + 10.0

    result = analyze_divisions(sample)

    assert result.iloc[0]["Financial Status"] == (
        "Loss Making"
    )

    assert result.iloc[0]["Structural Margin Risk Flag"]


def test_zero_profit(df):

    sample = df.iloc[:5].copy()

    sample["Gross Profit"] = 0.0
    sample["Cost"] = sample["Sales"]

    result = analyze_divisions(sample)

    assert result["Financial Efficiency Index"].isna().all()

    assert result["Profit Contribution (%)"].isna().all()


def test_original_division_preserved(df):

    product = df.loc[
        df["Product Name"].eq("Fizzy Lifting Drinks")
    ]

    assert not product.empty

    assert set(product["Division"]) == {"Sugar"}


def test_division_charts(df, divisions):

    summary = division_analysis_summary(df, divisions)

    charts = build_division_charts(
        df,
        divisions,
        summary["portfolio_margin_percent"],
    )

    assert len(charts) == 6

    for chart in charts.values():
        assert len(chart.data) > 0


def test_generated_reports():

    output = ROOT / "reports/divisions"

    summary_path = output / "division_summary.json"

    assert summary_path.is_file()

    summary = json.loads(
        summary_path.read_text(encoding="utf-8")
    )

    assert summary["total_divisions"] == 3
    assert summary["generated_tables"] == 7
    assert summary["generated_charts"] == 6

    assert len(list(
        (output / "tables").glob("*.csv")
    )) == 7

    assert len(list(
        (output / "charts").glob("*.html")
    )) == 6
