from datetime import date
from dataclasses import replace
import pandas as pd
import pytest
from src.analytics.brief import findings, comparisons, intervention, outlook
from src.data.loader import ROOT, load_processed_data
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
    (64.75,65,"Monitor"), (64.74,65,"Medium"), (45,65,"Medium"),
    (-1,0,"Critical"), (70,100,"Medium")])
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


def test_business_order(orders):
    table = build_recommendations(orders)
    actions = table[table.Area.eq("Margin improvement")].set_index("Entity")
    assert list(actions.index[:2]) == ["Lickable Wallpaper", "Kazookles"]
    assert actions.loc["Fun Dip","Priority"] == "Medium"
    p = products(checked(orders),65)
    assert list(p.loc[p.Review,"Product"]) == list(actions.index)
    assert list(p.loc[p.Review,"Priority"]) == list(actions.Priority)


def test_tolerance_in_chocolate(orders):
    rows = overview_data(orders, replace(scope, division="Chocolate"))[-1]
    assert "Monitor Wonka Bar - Milk Chocolate" in rows[-1][1]
    assert "Start with" not in rows[-1][1]


def test_score_factors():
    from src.analytics.priority import decision
    base = decision(1000,500,10,65)[1]
    assert decision(2000,1000,10,65)[1] > base
    assert decision(1000,500,50,65)[1] > base
    assert decision(1500,825,10,65)[1] < base
    assert decision(100000,64900,100,65) == ("Monitor",0)


def test_daylight_and_drilldown():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120).run()
    app.toggle(key="ni_day").set_value(True).run()
    assert not app.exception
    app.sidebar.radio[0].set_value("Product Profitability").run()
    assert not app.exception
    app.selectbox(key="ni_detail_sku").set_value("OTH-KAZ-38000").run()
    assert not app.exception
    assert any("Score 80.07" in el.value for el in app.markdown)
    app.sidebar.selectbox[0].set_value("Chocolate").run()
    assert not app.exception
    assert "OTH-KAZ-38000" != app.selectbox(key="ni_detail_sku").value
