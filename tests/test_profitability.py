import json

import pytest

from src.data.loader import (
    ROOT,
    load_processed_data,
)

from src.analytics.profitability import (
    analyze_products,
    product_leaderboard,
    profitability_thresholds,
    performance_category_summary,
    search_products,
    product_analysis_summary,
)

from src.visualization.product_charts import (
    build_product_charts,
)


@pytest.fixture(scope="module")
def df():

    return load_processed_data()


@pytest.fixture(scope="module")
def analysis(df):

    return analyze_products(df)


def test_all_products_present(analysis):

    products, _ = analysis

    assert len(products) == 15


def test_no_duplicate_products(analysis):

    products, _ = analysis

    assert products["Product ID"].is_unique


def test_profit_reconciliation(df, analysis):

    products, _ = analysis

    assert products["Gross_Profit"].sum() == (
        pytest.approx(df["Gross Profit"].sum())
    )


def test_revenue_reconciliation(df, analysis):

    products, _ = analysis

    assert products["Revenue"].sum() == (
        pytest.approx(df["Sales"].sum())
    )


def test_profit_leaderboard(df):

    result = product_leaderboard(df)

    assert result.iloc[0]["Product Name"] == (
        "Wonka Bar - Scrumdiddlyumptious"
    )


def test_margin_leaderboard(df):

    result = product_leaderboard(
        df,
        "Gross Margin (%)",
    )

    assert result.iloc[0]["Product Name"] == (
        "Everlasting Gobstopper"
    )

    assert result.iloc[0]["Gross Margin (%)"] == (
        pytest.approx(80)
    )


def test_revenue_leaderboard(df):

    result = product_leaderboard(df, "Revenue")

    assert result.iloc[0]["Product Name"] == (
        "Wonka Bar - Triple Dazzle Caramel"
    )


def test_lowest_margin(analysis):

    products, _ = analysis

    row = products.loc[
        products["Gross Margin (%)"].idxmin()
    ]

    assert row["Product Name"] == "Kazookles"

    assert row["Gross Margin (%)"] == (
        pytest.approx(7.69, abs=0.01)
    )


def test_default_threshold(df):

    thresholds = profitability_thresholds(df)

    expected = (
        df["Gross Profit"].sum()
        / df["Sales"].sum()
        * 100
    )

    assert thresholds["margin_threshold"] == (
        pytest.approx(expected)
    )


def test_threshold_twenty(df):

    products, _ = analyze_products(
        df,
        margin_threshold=20,
    )

    risky = products.loc[
        products["Margin Risk Flag"],
        "Product Name",
    ].tolist()

    assert risky == ["Kazookles"]


def test_threshold_zero(df):

    products, _ = analyze_products(
        df,
        margin_threshold=0,
    )

    assert not products["Margin Risk Flag"].any()


def test_threshold_hundred(df):

    products, _ = analyze_products(
        df,
        margin_threshold=100,
    )

    assert products["Margin Risk Flag"].all()


def test_threshold_boundary(df):

    products, _ = analyze_products(
        df,
        margin_threshold=80,
    )

    row = products.loc[
        products["Product Name"].eq(
            "Everlasting Gobstopper"
        )
    ].iloc[0]

    assert row["High Margin"]


@pytest.mark.parametrize(
    "threshold",
    [-1, 101, float("nan"), float("inf")],
)
def test_invalid_threshold(df, threshold):

    with pytest.raises(ValueError):

        analyze_products(
            df,
            margin_threshold=threshold,
        )


def test_valid_categories(analysis):

    products, _ = analysis

    valid = {
        "Star Product",
        "Margin Risk",
        "Growth Potential",
        "Underperformer",
    }

    assert set(
        products["Performance Category"]
    ).issubset(valid)


def test_category_totals(analysis):

    products, _ = analysis

    summary = performance_category_summary(
        products
    )

    assert summary["Products"].sum() == 15

    assert summary["Gross_Profit"].sum() == (
        pytest.approx(
            products["Gross_Profit"].sum()
        )
    )


def test_search_product(analysis):

    products, _ = analysis

    result = search_products(
        products, "kazookles"
    )

    assert len(result) == 1

    assert result.iloc[0]["Product Name"] == (
        "Kazookles"
    )


def test_search_product_id(analysis):

    products, _ = analysis

    result = search_products(
        products,
        products.iloc[0]["Product ID"],
    )

    assert len(result) == 1


def test_search_no_match(analysis):

    products, _ = analysis

    result = search_products(
        products,
        "nonexistent-product-123",
    )

    assert result.empty


def test_search_literal_regex(analysis):

    products, _ = analysis

    result = search_products(products, "[")

    assert result.empty


def test_recommendations(analysis):

    products, _ = analysis

    assert products[
        "Recommended Action"
    ].str.len().gt(0).all()


def test_small_sample_flag(analysis):

    products, _ = analysis

    assert (
        products["Small Sample Flag"]
        == products["Records"].lt(10)
    ).all()


def test_high_profit_high_margin(analysis):

    products, _ = analysis

    expected = (
        products["High Profit"]
        & products["High Margin"]
    )

    assert (
        products["High Profit High Margin"]
        == expected
    ).all()


def test_high_sales_low_margin(analysis):

    products, _ = analysis

    expected = (
        products["High Sales"]
        & ~products["High Margin"]
    )

    assert (
        products["High Sales Low Margin"]
        == expected
    ).all()


def test_low_sales_low_profit(analysis):

    products, _ = analysis

    expected = (
        ~products["High Sales"]
        & ~products["High Profit"]
    )

    assert (
        products["Low Sales Low Profit"]
        == expected
    ).all()


def test_empty_dataset(df):

    products, thresholds = analyze_products(
        df.iloc[0:0]
    )

    assert products.empty

    summary = product_analysis_summary(
        products,
        thresholds,
    )

    assert summary["total_products"] == 0


def test_filtered_dataset(df):

    sample = df.loc[
        df["Division"].eq("Chocolate")
    ]

    products, _ = analyze_products(sample)

    assert len(products) == 5

    assert products[
        "Revenue Contribution (%)"
    ].sum() == pytest.approx(100)


def test_negative_profit_retained(df):

    sample = df.iloc[:1].copy()

    sample["Cost"] = sample["Sales"] + 5
    sample["Gross Profit"] = -5.0

    products, _ = analyze_products(
        sample,
        margin_threshold=20,
    )

    assert products.iloc[0]["Gross_Profit"] == -5

    assert "Investigate losses" in (
        products.iloc[0]["Recommended Action"]
    )


def test_product_charts(analysis):

    products, thresholds = analysis

    charts = build_product_charts(
        products,
        thresholds,
    )

    assert len(charts) == 5

    for figure in charts.values():

        assert len(figure.data) > 0


def test_invalid_ranking_metric(df):

    with pytest.raises(ValueError):

        product_leaderboard(
            df, "Invalid Metric"
        )


def test_generated_reports():

    path = (
        ROOT
        / "reports/products"
        / "product_analysis_summary.json"
    )

    assert path.is_file()

    summary = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert summary["total_products"] == 15
    assert summary["generated_tables"] == 10
    assert summary["generated_charts"] == 5

    tables = ROOT / "reports/products/tables"
    charts = ROOT / "reports/products/charts"

    assert len(list(tables.glob("*.csv"))) == 10
    assert len(list(charts.glob("*.html"))) == 5


def test_profit_contribution(analysis):

    products, _ = analysis

    assert products[
        "Profit Contribution (%)"
    ].sum() == pytest.approx(100)
