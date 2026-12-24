from datetime import date
from dataclasses import replace
import pandas as pd
import pytest
from src.analytics.brief import findings, comparisons, intervention, outlook
from src.data.loader import load_processed_data
from src.ui.filters import DashboardFilters
from src.ui.brief import overview_data, report
from src.nassau_review.analysis import checked, products
from src.analytics.recommendations import build_recommendations

scope = DashboardFilters(date(2024,1,2), date(2025,12,31))


@pytest.fixture(scope="module")
def orders():
    return load_processed_data()


def test_reference_brief(orders):
    m, p, months, (changes, note), rows = overview_data(orders, scope)
    assert changes["Total Revenue"] == pytest.approx(44.6392793)
    assert changes["Gross Profit"] == pytest.approx(44.926075)
    assert changes["Gross Margin"] == pytest.approx(0.130526)
    assert "95.06%" in rows[2][1]
    assert "1,990.74" in rows[-1][1]
    assert report(scope, rows, m, note, changes).startswith(b"%PDF-")


def test_filtered(orders):
    f = replace(scope, division="Sugar", start_date=date(2025,1,2))
    m, p, months, (deltas, note), rows = overview_data(orders, f)
    assert m["records"] == 28
    assert "2024" in note
    assert "Kazookles" not in str(rows)


def test_no_prior_year(orders):
    assert not comparisons(orders, replace(scope, end_date=date(2024,12,31)))[0]


def test_monitor_alignment(orders):
    table = build_recommendations(orders)
    row = table.loc[table.Entity.str.contains("Milk Chocolate") & table.Area.eq("Margin improvement")].iloc[0]
    assert row.Priority == "Monitor"
    assert "20.67" in row.Evidence
    p = products(checked(orders), 65)
    assert p.loc[p.Product.str.contains("Milk Chocolate"), "Priority"].item() == "Monitor"
    assert p.Review.sum() == 9


@pytest.mark.parametrize("profit,target,priority", [
    (64.75,65,"Monitor"), (64.74,65,"Medium"), (45,65,"High"),
    (-1,0,"Critical"), (70,100,"High")])
def test_review(profit,target,priority):
    kind, evidence, _ = intervention(dict(Revenue=100, Gross_Profit=profit, Records=21,
        **{"Small Sample Flag":False,"Portfolio Review Flag":False}),target)
    assert kind == priority
    if target == 100:
        assert "unattainable" in evidence


def test_losses():
    p = pd.DataFrame({"Product ID":["1"],"Product Name":["Example"],"Revenue":[100],
                      "Gross_Profit":[-1],"Gross Margin (%)":[-1]})
    assert "No positive" in findings(p,65)[2][1]


def test_rolling():
    m = pd.DataFrame({"Period":pd.period_range("2024-01",periods=24,freq="M").astype(str),
                      "Revenue":range(100,124),"Gross_Profit":range(24)})
    month, n, x = outlook(m,scope.start_date,scope.end_date)
    assert (month,n)==("2026-01",20)
    assert list(x.Estimate)==[122,22]
    assert list(x.Upper)==[124,24]
    assert not outlook(m.drop(12),scope.start_date,scope.end_date)
    assert not outlook(m,scope.start_date,date(2025,12,12))
