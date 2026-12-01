import json

import pandas as pd
import pytest

from src.data.loader import (
    ROOT,
    load_processed_data,
)

from src.analytics.pareto import (
    analyze_concentration,
    build_pareto_table,
    concentration_summary,
    concentration_index,
    dependency_indicators,
)

from src.visualization.pareto_charts import (
    build_pareto_charts,
)


@pytest.fixture(scope="module")
def df():

    return load_processed_data()


@pytest.fixture(scope="module")
def analysis(df):

    return analyze_concentration(df)


def test_product_counts(analysis):

    revenue, profit, _ = analysis

    assert len(revenue) == 15
    assert len(profit) == 15


def test_unique_products(analysis):

    revenue, profit, _ = analysis

    assert revenue["Product ID"].is_unique
    assert profit["Product ID"].is_unique


def test_revenue_reconciliation(df, analysis):

    revenue, _, _ = analysis

    assert revenue["Revenue"].sum() == pytest.approx(
        df["Sales"].sum()
    )


def test_profit_reconciliation(df, analysis):

    _, profit, _ = analysis

    assert profit["Gross_Profit"].sum() == pytest.approx(
        df["Gross Profit"].sum()
    )


def test_revenue_sorting(analysis):

    revenue, _, _ = analysis

    assert revenue["Revenue"].is_monotonic_decreasing


def test_profit_sorting(analysis):

    _, profit, _ = analysis

    assert profit["Gross_Profit"].is_monotonic_decreasing


@pytest.mark.parametrize("position", [0, 1])
def test_contribution_totals(analysis, position):

    table = analysis[position]

    assert table[
        "Individual Contribution (%)"
    ].sum() == pytest.approx(100)


@pytest.mark.parametrize("position", [0, 1])
def test_cumulative_contribution(analysis, position):

    table = analysis[position]

    cumulative = table[
        "Cumulative Contribution (%)"
    ]

    assert cumulative.is_monotonic_increasing

    assert cumulative.iloc[-1] == pytest.approx(100)


@pytest.mark.parametrize("position", [0, 1])
def test_minimal_threshold_crossing(analysis, position):

    table = analysis[position]

    count = int(table["Core Contributor"].sum())

    cumulative = table[
        "Cumulative Contribution (%)"
    ]

    assert cumulative.iloc[count - 1] >= 80 - 1e-9

    if count > 1:
        assert cumulative.iloc[count - 2] < 80


def test_profit_core_count(analysis):

    _, _, summary = analysis

    assert summary["profit"]["required_products"] == 5


def test_top_five_profit_share(analysis):

    _, _, summary = analysis

    assert summary["profit"][
        "top_5_contribution_percent"
    ] == pytest.approx(95.06, abs=0.01)


def test_top_five_revenue_share(analysis):

    _, _, summary = analysis

    assert summary["revenue"][
        "top_5_contribution_percent"
    ] == pytest.approx(92.88, abs=0.01)


def test_top_revenue_product(analysis):

    revenue, _, _ = analysis

    assert revenue.iloc[0]["Product Name"] == (
        "Wonka Bar - Triple Dazzle Caramel"
    )


def test_top_profit_product(analysis):

    _, profit, _ = analysis

    assert profit.iloc[0]["Product Name"] == (
        "Wonka Bar - Scrumdiddlyumptious"
    )


def test_hhi_range(analysis):

    _, _, summary = analysis

    for key in ["revenue", "profit"]:

        hhi = summary[key]["hhi"]

        assert 0 < hhi <= 10000


def test_effective_product_count(analysis):

    _, _, summary = analysis

    for key in ["revenue", "profit"]:

        values = summary[key]

        assert values[
            "effective_product_count"
        ] == pytest.approx(
            10000 / values["hhi"]
        )


def test_top_shares_ordered(analysis):

    _, _, summary = analysis

    for key in ["revenue", "profit"]:

        values = summary[key]

        assert (
            values["top_1_contribution_percent"]
            <= values["top_3_contribution_percent"]
            <= values["top_5_contribution_percent"]
            <= 100 + 1e-8
        )


def test_exact_threshold():

    products = pd.DataFrame(
        {
            "Product ID": ["A", "B", "C"],
            "Product Name": ["A", "B", "C"],
            "Revenue": [50.0, 30.0, 20.0],
        }
    )

    table = build_pareto_table(
        products,
        "Revenue",
        80,
    )

    assert table["Core Contributor"].sum() == 2


def test_crossing_threshold():

    products = pd.DataFrame(
        {
            "Product ID": ["A", "B", "C"],
            "Product Name": ["A", "B", "C"],
            "Revenue": [50.0, 35.0, 15.0],
        }
    )

    table = build_pareto_table(
        products,
        "Revenue",
        80,
    )

    assert table["Core Contributor"].sum() == 2

    assert table.iloc[1][
        "Cumulative Contribution (%)"
    ] == pytest.approx(85)


def test_equal_distribution_hhi():

    products = pd.DataFrame(
        {
            "Product ID": ["A", "B", "C", "D"],
            "Product Name": ["A", "B", "C", "D"],
            "Revenue": [25.0, 25.0, 25.0, 25.0],
        }
    )

    table = build_pareto_table(products)

    assert concentration_index(table) == pytest.approx(
        2500
    )


def test_single_product(df):

    sample = df.iloc[:1].copy()

    _, _, summary = analyze_concentration(sample)

    assert summary["revenue"][
        "required_products"
    ] == 1

    assert summary["revenue"]["hhi"] == (
        pytest.approx(10000)
    )


def test_full_threshold(df):

    revenue, profit, _ = analyze_concentration(
        df, threshold=100
    )

    assert revenue["Core Contributor"].sum() == 15
    assert profit["Core Contributor"].sum() == 15


def test_losses_preserved():

    products = pd.DataFrame(
        {
            "Product ID": ["A", "B", "C"],
            "Product Name": ["A", "B", "C"],
            "Gross_Profit": [80.0, 20.0, -30.0],
        }
    )

    table = build_pareto_table(
        products,
        "Gross_Profit",
    )

    summary = concentration_summary(
        table,
        "Gross_Profit",
    )

    assert summary["total_metric"] == 70

    assert summary["concentration_base"] == 100

    assert summary["negative_value_products"] == 1

    assert summary["negative_value_total"] == -30

    assert summary["required_products"] == 1

    assert len(table) == 3


def test_no_positive_profit():

    products = pd.DataFrame(
        {
            "Product ID": ["A", "B"],
            "Product Name": ["A", "B"],
            "Gross_Profit": [-10.0, 0.0],
        }
    )

    table = build_pareto_table(
        products,
        "Gross_Profit",
    )

    summary = concentration_summary(
        table,
        "Gross_Profit",
    )

    assert not summary["available"]

    assert summary["required_products"] is None

    assert summary["hhi"] is None


def test_empty_dataset(df):

    revenue, profit, summary = (
        analyze_concentration(df.iloc[0:0])
    )

    assert revenue.empty
    assert profit.empty

    assert not summary["revenue"]["available"]
    assert not summary["profit"]["available"]


@pytest.mark.parametrize(
    "threshold",
    [0, -1, 101, float("nan"), float("inf")],
)
def test_invalid_threshold(df, threshold):

    with pytest.raises(ValueError):

        analyze_concentration(
            df,
            threshold,
        )


def test_invalid_metric():

    products = pd.DataFrame(
        {
            "Product ID": ["A"],
            "Product Name": ["A"],
            "Revenue": [100],
        }
    )

    with pytest.raises(ValueError):

        build_pareto_table(
            products,
            "Invalid Metric",
        )


def test_filtered_division(df):

    sample = df.loc[
        df["Division"].eq("Chocolate")
    ]

    revenue, profit, _ = analyze_concentration(
        sample
    )

    assert len(revenue) == 5
    assert len(profit) == 5


def test_dependency_indicators(analysis):

    _, _, summary = analysis

    assert len(
        dependency_indicators(summary)
    ) == 2


def test_charts(analysis):

    revenue, profit, summary = analysis

    charts = build_pareto_charts(
        revenue,
        profit,
        summary,
    )

    assert len(charts) == 4

    for figure in charts.values():

        assert len(figure.data) > 0


def test_generated_reports():

    output = ROOT / "reports/pareto"

    path = output / "pareto_summary.json"

    assert path.is_file()

    summary = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert summary["generated_tables"] == 5
    assert summary["generated_charts"] == 4

    assert len(list(
        (output / "tables").glob("*.csv")
    )) == 5

    assert len(list(
        (output / "charts").glob("*.html")
    )) == 4
