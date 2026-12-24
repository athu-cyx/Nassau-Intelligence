import pandas as pd
import pytest
from src.nassau_review.analysis import (
    checked, FinancialDataError, persistence, products, sensitivity,
)


def sample():
    rows = []
    for year, values in [(2024, [30, 40, 70, 80]), (2025, [20, 70, 10, 65])]:
        for i, gp in enumerate(values):
            rows.append([len(rows), f"{year}-01-01", str(i), f"Item {i}",
                         "Test", 100, gp, 100-gp, 1])
    return pd.DataFrame(rows, columns=["Row ID", "Order Date", "Product ID",
                        "Product Name", "Division", "Sales", "Gross Profit", "Cost", "Units"])


@pytest.mark.parametrize("col,value", [
    ("Sales", 0), ("Sales", float("inf")), ("Cost", -1), ("Gross Profit", 30.01),
    ("Order Date", "2024-02-31"), ("Product Name", ""), ("Division", "X"),
    ("Units", -1), ("Units", 0.5), ("Row ID", 1), ("Product ID", None),
])
def test_bad_row(col, value):
    df = sample().astype(object)
    df.loc[0, col] = value
    with pytest.raises(FinancialDataError):
        checked(df)


def test_weighted_loss_and_missing_units():
    df = sample().iloc[[0, 4]].copy()
    df.loc[0, ["Sales", "Cost", "Gross Profit", "Units"]] = [10, 15, -5, None]
    row = products(checked(df), 65).iloc[0]
    assert row["Margin %"] == pytest.approx(1500/110)
    assert row.Gap == pytest.approx(56.5)
    assert products(checked(df.iloc[:1]), 65).iloc[0].Priority == "Critical"


def test_cutoffs():
    d = checked(sample().tail(4))
    p = products(d, 65)
    assert not p.loc["3", "Review"]
    assert p.loc["0", "Priority"] == "Medium"
    assert p.Gap.sum() == 100
    assert products(d, 40).loc["0", "Priority"] == "Medium"
    assert products(d, 39).loc["0", "Priority"] == "Medium"


def test_forward_screen_all_four_outcomes():
    d = checked(sample())
    r = persistence(d, 65)
    assert [r[k] for k in ("TP", "FP", "FN", "TN")] == [1, 1, 1, 1]
    assert r["Precision"] == r["Recall"] == 50
    assert persistence(d, 0)["Precision"] is None
    assert persistence(d.head(4), 65) is None
    assert persistence(d.iloc[[0, 5]], 65)["Shared"] == 0
    assert persistence(d.iloc[1:], 65)["Later only"] == 1


def test_sensitivity():
    d = checked(sample())
    assert sensitivity(d, 65)["Total gap"].is_monotonic_increasing
    assert sensitivity(d, 100)["Target %"].tolist() == [95, 100]
    with pytest.raises(ValueError):
        products(d, 101)


def test_panel():
    from streamlit.testing.v1 import AppTest
    def demo():
        import pandas as pd
        from src.nassau_review.panel import render_review
        df = pd.DataFrame({"Row ID": [1, 2], "Order Date": ["2024-01-01", "2025-01-01"],
                           "Product ID": ["A"]*2, "Product Name": ["Item"]*2,
                           "Sales": [100]*2, "Cost": [70]*2, "Gross Profit": [30]*2,
                           "Division": ["Demo"]*2, "Units": [1]*2})
        render_review(df, 65)
    result = AppTest.from_function(demo).run(timeout=30)
    assert not result.exception and not result.error
    assert result.metric[2].value == "70.00"
    assert len(result.dataframe) == 2
