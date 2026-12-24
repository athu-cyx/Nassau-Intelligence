import pandas as pd
import pytest

from src.data.loader import load_processed_data
from src.data.validation import validate_cleaned_data
from src.data.cleaning import clean_dataset
from src.analytics import recommendations as engine
from src.nassau_review.analysis import checked, products, persistence


@pytest.fixture(scope="module")
def orders():
    return load_processed_data()


@pytest.mark.parametrize("column", ["Order ID", "Product ID", "Product Name", "Division", "Row ID"])
def test_whitespace(orders, column):
    frame = orders.head(2).copy()
    frame[column] = "   "
    with pytest.raises(ValueError):
        validate_cleaned_data(frame)


def test_wrong_date_type(orders):
    frame = orders.head(2).copy()
    frame["Order Date"] = "2024-02-31"
    with pytest.raises(ValueError, match="Order Date"):
        validate_cleaned_data(frame)


def test_missing_raw_column(orders):
    with pytest.raises(ValueError, match="Missing columns"):
        clean_dataset(orders.head(1).drop(columns="Sales"))


def test_duplicate_headers(orders):
    df = orders.head(1)
    with pytest.raises(ValueError, match="Duplicate column"):
        validate_cleaned_data(pd.concat([df, df[["Sales"]]], axis=1))


def test_sparse_loss(orders):
    df = orders.head(1).copy()
    df["Gross Profit"] = -5.0
    df["Cost"] = df["Sales"] + 5.0
    row = products(checked(df), 65).iloc[0]
    assert (row.Priority, row.Evidence) == ("Critical", "Sparse")
    assert "loss" in row.Action


def test_historical_counts(orders):
    result = persistence(checked(orders), 65)
    assert [result[k] for k in ("Shared", "Later only", "TP", "FP", "FN", "TN")] == [12, 3, 8, 0, 0, 4]


def test_rank_within_area(monkeypatch):
    frame = pd.DataFrame({
        "Product Name": ["Alpha", "Zulu", "Delta", "Beta"],
        "Gross Margin (%)": [50., 50., 50., 30.],
        "Revenue": [100., 500., 100., 10.],
        "Gross_Profit": [50., 250., 50., 3.],
        "Risk Level": ["Medium", "Medium", "Medium", "High"],
        "Margin Poor Flag": True, "Small Sample Flag": False,
        "Portfolio Review Flag": False, "Margin Shortfall (pp)": [15, 15, 15, 35],
    })
    monkeypatch.setattr(engine, "analyze_cost_structure", lambda *a, **k: (frame, {}))
    monkeypatch.setattr(engine, "analyze_concentration", lambda d: (None, None, {"profit": {"available": False}}))
    monkeypatch.setattr(engine, "analyze_divisions", lambda d: pd.DataFrame({"Structural Margin Risk Flag": [False]}))
    monkeypatch.setattr(engine, "region_performance", lambda d: pd.DataFrame({"Revenue Dependency Flag": [False]}))
    result = engine.build_recommendations(frame)
    # Financial exposure breaks severity ties. Identical scores sort by product name.
    assert result.loc[result.Area.eq("Margin improvement"), "Entity"].tolist() == ["Zulu", "Alpha", "Delta", "Beta"]
    assert list(result) == ["Priority", "Area", "Entity", "Evidence", "Recommended Action"]
