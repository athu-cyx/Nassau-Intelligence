from dataclasses import replace
from datetime import date
import math
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from src.analytics.priority import Policy, assess, decision
from src.analytics.scenarios import simulate, targets
from src.data.loader import load_processed_data, ROOT
from src.ui.filters import DashboardFilters
from src.ui.brief import overview_data, report
from src.analytics.recommendations import build_recommendations
from src.nassau_review.analysis import checked, products


@pytest.mark.parametrize("target",[0,40,65,75,100])
def test_one_decision_order(target):
    d = load_processed_data()
    a = products(checked(d),target)
    b = build_recommendations(d,target)
    b = b[b.Area.isin(["Product profitability","Margin improvement"])]
    assert list(a.Product[a.Review]) == list(b.Entity)
    assert list(a.Priority[a.Review]) == list(b.Priority)
    assert list(a.Action[a.Review]) == list(b["Recommended Action"])


def test_weights_and_evidence():
    v = decision(500,150,20,65)
    assert decision(500,150,20,65,0)[1] < v[1]
    assert decision(500,150,20,65,strategic=True)[1] > v[1]
    assert decision(500,150,20,65,revenue_share=.5,profit_share=.5)[1] > v[1]
    with pytest.raises(ValueError):
        Policy(weights=(10,))
    with pytest.raises(ValueError):
        decision(0,0,10,50)


@pytest.mark.parametrize("units,volume,target,price",[
    (10,0,60,10),(10,20,60,10),(10,-100,60,None),(10,0,100,None),(None,0,60,None)])
def test_target_math(units,volume,target,price):
    model = simulate(100,50,price=10,unit_cost=-20,volume=volume)
    out = targets(model,50,units,target)
    if price is None:
        assert out["Target unit price"] is None
    else:
        assert out["Target unit price"] == pytest.approx(price)
    if volume == -100:
        assert out["Cost reduction needed"] is None
    elif target == 60:
        assert out["Cost reduction needed"] == 0


def test_reports_and_metrics():
    df = load_processed_data()
    filters = DashboardFilters(date(2024,1,2),date(2025,12,31))
    for f,gm,count,gap in [(filters,65.91,9,1990.74),(replace(filters,division="Chocolate"),67.45,1,20.67)]:
        m,p,t,(change,note),rows = overview_data(df,f)
        assert round(m["gross_margin_percent"],2)==gm
        assert p["Margin Risk Flag"].sum()==count
        assert round((p.Revenue*.65-p.Gross_Profit).clip(lower=0).sum(),2)==gap
        assert m["total_revenue"]-m["total_cost"]==pytest.approx(m["gross_profit"])
        assert report(f,rows,m,note,change,p,t).count(b"/Type /Page\n")==2


def test_scope_and_controls():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=90).run()
    def check():
        assert not app.exception and not app.error
    check()
    app.sidebar.radio[0].set_value("Product Profitability").run()
    app.selectbox(key="product_category").select_index(1).run()
    check()
    app.sidebar.radio[0].set_value("Cost & Margin Diagnostics").run()
    app.slider(key="scenario_cost").set_value(-10).run()
    app.slider(key="simulation_target_65.0").set_value(75.).run()
    check()
    app.sidebar.radio[0].set_value("Profit Concentration").run()
    app.slider(key="pareto_threshold").set_value(85).run()
    app.slider(key="scenario_shock").set_value(15).run()
    check()
    app.sidebar.radio[0].set_value("Factory & Regional Insights").run()
    app.slider(key="geography_threshold").set_value(25).run()
    check()
    app.sidebar.radio[0].set_value("Strategic Recommendations").run()
    app.selectbox(key="strategy_priority").set_value("High").run()
    check()
    assert any("Lickable Wallpaper" in v.value for v in app.markdown)


def test_local_chart_data():
    from src.analytics.geography import analyze_geography
    from src.visualization.geography_charts import offline_factory_map
    from src.visualization.eda_charts import cost_sales_scatter_chart
    df=load_processed_data()
    tables,_ = analyze_geography(df)
    geo=offline_factory_map(tables["factory_performance"])
    assert len(geo.data)==2 and len(geo.data[1].x)==5
    assert all(t.type=="scatter" for t in geo.data)
    dots=cost_sales_scatter_chart(df)
    assert all(t.type=="scatter" for t in dots.data)
    assert sum(sum(row[0] for row in t.customdata) for t in dots.data)==len(df)
