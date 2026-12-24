from xml.etree import ElementTree as ET
import pandas as pd
import pytest
from src.data.loader import load_processed_data
from src.ui.card_plots import series_for, card_plots, action_plots
from src.analytics.cost_analysis import analyze_cost_structure
from src.analytics.pareto import analyze_concentration


def test_card_series_reconcile():
    df = load_processed_data()
    months = df["Order Date"].dt.to_period("M")
    last = df.loc[months == months.max()]
    for target in [40, 65, 85]:
        p, meta = analyze_cost_structure(last, target)
        assert list(series_for(df, "products", target).iloc[-1]) == pytest.approx([
            len(p), last["Gross Profit"].sum(), p["High Profit High Margin"].sum(),
            p["Margin Risk Flag"].sum()])
        assert list(series_for(df, "diagnostics", target).iloc[-1]) == pytest.approx([
            meta["portfolio_cost_ratio"],p["Cost Heavy Flag"].sum(),p["Margin Poor Flag"].sum(),
            p["Repricing Review Flag"].sum(),p["Required Cost Reduction"].sum(),
            p["Cost Negotiation Flag"].sum(),p["Portfolio Review Flag"].sum()])
        _, _, totals = analyze_concentration(last, target)
        assert list(series_for(df, "concentration", target).iloc[-1]) == pytest.approx([
            totals[metric][field] for field in ("required_products","top_5_contribution_percent",
                                               "hhi","effective_product_count")
            for metric in ("revenue","profit")])
    assert series_for(df, "trends").iloc[-1,1] == pytest.approx(.514416, abs=1e-6)


def test_svg_filter_and_gaps():
    df = load_processed_data()
    sku = df[df["Product Name"] == "Kazookles"]
    assert (series_for(sku, "products").iloc[:,0] == 1).all()
    assert series_for(sku,"products",0).iloc[:,3].sum() == 0
    assert series_for(sku,"products",65).iloc[:,3].sum() > 0
    m = df["Order Date"].dt.to_period("M")
    sparse = df[m.isin([m.min(), m.max()])]
    svg = ET.fromstring(card_plots(sparse, "division_view")[0])
    assert svg.find("svg/path").attrib["d"].count("M") == 2
    assert len(ET.fromstring(card_plots(sku.head(1), "products")[1]).findall("svg/circle")) == 1
    assert len(ET.fromstring(action_plots(pd.DataFrame({"Priority":["High","Monitor"]}))[0])
               .findall("svg/rect")) == 4
