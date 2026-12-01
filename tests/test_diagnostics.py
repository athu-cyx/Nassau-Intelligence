import json

import numpy as np
import pytest

from src.data.loader import ROOT, load_processed_data

from src.analytics.cost_analysis import (
    analyze_cost_structure,
    risk_summary,
    diagnostic_summary,
)

from src.visualization.diagnostic_charts import (
    build_diagnostic_charts,
)


@pytest.fixture(scope="module")
def df():
    return load_processed_data()


@pytest.fixture(scope="module")
def analysis(df):
    return analyze_cost_structure(df)


def test_product_count(analysis):

    products, _ = analysis

    assert len(products) == 15


def test_unique_products(analysis):

    products, _ = analysis

    assert products["Product ID"].is_unique


@pytest.mark.parametrize(
    "source, result",
    [
        ("Sales", "Revenue"),
        ("Cost", "Total_Cost"),
        ("Gross Profit", "Gross_Profit"),
    ],
)
def test_financial_totals(df, analysis, source, result):

    products, _ = analysis

    assert products[result].sum() == pytest.approx(
        df[source].sum()
    )


def test_cost_ratio(analysis):

    products, _ = analysis

    expected = (
        products["Total_Cost"]
        / products["Revenue"]
        * 100
    )

    assert np.allclose(
        products["Cost Ratio (%)"],
        expected,
    )


def test_margin_cost_identity(analysis):

    products, _ = analysis

    assert np.allclose(
        products["Gross Margin (%)"]
        + products["Cost Ratio (%)"],
        100,
    )


def test_highest_cost_ratio(analysis):

    products, _ = analysis

    row = products.loc[
        products["Cost Ratio (%)"].idxmax()
    ]

    assert row["Product Name"] == "Kazookles"

    assert row["Cost Ratio (%)"] == pytest.approx(
        92.31,
        abs=0.01,
    )


def test_lowest_margin(analysis):

    products, _ = analysis

    row = products.loc[
        products["Gross Margin (%)"].idxmin()
    ]

    assert row["Product Name"] == "Kazookles"


def test_default_threshold(df, analysis):

    _, metadata = analysis

    expected = (
        df["Gross Profit"].sum()
        / df["Sales"].sum()
        * 100
    )

    assert metadata["margin_threshold"] == pytest.approx(
        expected
    )


def test_twenty_percent_threshold(df):

    products, _ = analyze_cost_structure(
        df,
        margin_threshold=20,
    )

    flagged = products.loc[
        products["Margin Poor Flag"],
        "Product Name",
    ].tolist()

    assert flagged == ["Kazookles"]


def test_zero_threshold(df):

    products, _ = analyze_cost_structure(
        df,
        margin_threshold=0,
    )

    assert not products["Margin Poor Flag"].any()

    assert products[
        "Required Cost Reduction"
    ].sum() == pytest.approx(0)


def test_hundred_percent_threshold(df):

    products, _ = analyze_cost_structure(
        df,
        margin_threshold=100,
    )

    assert products["Margin Poor Flag"].all()

    assert products[
        "Required Revenue Increase"
    ].isna().all()


@pytest.mark.parametrize(
    "threshold",
    [-1, 101, float("nan"), float("inf")],
)
def test_invalid_threshold(df, threshold):

    with pytest.raises(ValueError):
        analyze_cost_structure(
            df,
            margin_threshold=threshold,
        )


def test_cost_reduction_scenario(analysis):

    products, metadata = analysis

    new_cost = (
        products["Total_Cost"]
        - products["Required Cost Reduction"]
    )

    simulated_margin = (
        (products["Revenue"] - new_cost)
        / products["Revenue"]
        * 100
    )

    assert (
        simulated_margin
        >= metadata["margin_threshold"] - 1e-8
    ).all()


def test_revenue_increase_scenario(analysis):

    products, metadata = analysis

    new_revenue = (
        products["Revenue"]
        + products["Required Revenue Increase"]
    )

    simulated_margin = (
        (new_revenue - products["Total_Cost"])
        / new_revenue
        * 100
    )

    assert (
        simulated_margin
        >= metadata["margin_threshold"] - 1e-8
    ).all()


def test_nonnegative_cost_reduction(analysis):

    products, _ = analysis

    assert products[
        "Required Cost Reduction"
    ].ge(0).all()


def test_nonnegative_revenue_increase(analysis):

    products, _ = analysis

    assert products[
        "Required Revenue Increase"
    ].ge(0).all()


def test_no_reduction_above_target(analysis):

    products, _ = analysis

    healthy = products.loc[
        ~products["Margin Poor Flag"]
    ]

    assert healthy[
        "Required Cost Reduction"
    ].sum() == pytest.approx(0, abs=1e-8)


def test_cost_negotiation_flags(analysis):

    products, _ = analysis

    expected = (
        products["Cost Heavy Flag"]
        & products["Margin Poor Flag"]
    )

    assert (
        products["Cost Negotiation Flag"]
        == expected
    ).all()


def test_portfolio_review_flags(analysis):

    products, _ = analysis

    expected = (
        products["Margin Poor Flag"]
        & products["Low Sales Low Profit"]
    )

    assert (
        products["Portfolio Review Flag"]
        == expected
    ).all()


def test_risk_levels(analysis):

    products, _ = analysis

    allowed = {
        "Critical",
        "High",
        "Moderate",
        "Low",
    }

    assert set(
        products["Risk Level"]
    ).issubset(allowed)


def test_risk_summary(analysis):

    products, _ = analysis

    result = risk_summary(products)

    assert result["Products"].sum() == len(products)

    assert result["Revenue"].sum() == pytest.approx(
        products["Revenue"].sum()
    )


def test_recommendations_present(analysis):

    products, _ = analysis

    assert products[
        "Diagnostic Recommendation"
    ].str.len().gt(0).all()


def test_negative_profit(df):

    sample = df.iloc[:1].copy()

    sample["Cost"] = sample["Sales"] + 10
    sample["Gross Profit"] = -10.0

    products, _ = analyze_cost_structure(
        sample,
        margin_threshold=20,
    )

    assert products.iloc[0]["Risk Level"] == "Critical"

    assert products.iloc[0]["Gross_Profit"] == -10


def test_zero_manufacturing_cost(df):

    sample = df.iloc[:1].copy()

    sample["Cost"] = 0.0
    sample["Gross Profit"] = sample["Sales"]

    products, _ = analyze_cost_structure(
        sample,
        margin_threshold=100,
    )

    row = products.iloc[0]

    assert row["Gross Margin (%)"] == pytest.approx(100)

    assert row["Required Cost Reduction"] == 0

    assert row["Required Revenue Increase"] == 0

    assert not row["Margin Poor Flag"]


def test_empty_dataset(df):

    products, metadata = analyze_cost_structure(
        df.iloc[0:0]
    )

    assert products.empty

    result = diagnostic_summary(
        products,
        metadata,
    )

    assert result["total_products"] == 0


def test_filtered_division(df):

    sample = df.loc[
        df["Division"].eq("Chocolate")
    ]

    products, _ = analyze_cost_structure(sample)

    assert len(products) == 5

    assert products["Revenue"].sum() == pytest.approx(
        sample["Sales"].sum()
    )


def test_charts(df, analysis):

    products, metadata = analysis

    charts = build_diagnostic_charts(
        df,
        products,
        metadata,
    )

    assert len(charts) == 6

    for chart in charts.values():
        assert len(chart.data) > 0 or len(
            chart.layout.annotations
        ) > 0


def test_generated_reports():

    output = ROOT / "reports/diagnostics"

    path = output / "diagnostics_summary.json"

    assert path.is_file()

    summary = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert summary["total_products"] == 15
    assert summary["generated_tables"] == 8
    assert summary["generated_charts"] == 6

    assert len(list(
        (output / "tables").glob("*.csv")
    )) == 8

    assert len(list(
        (output / "charts").glob("*.html")
    )) == 6
