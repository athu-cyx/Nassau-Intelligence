import pandas as pd
import pytest
from src.analytics.scenarios import simulate, exposure, bridge


@pytest.mark.parametrize("p,c,v", [(0,0,0), (5,-3,-9), (-5,3,7), (0,0,-100), (50,-50,100)])
def test_effects_reconcile(p, c, v):
    r = simulate(100, 40, p, c, v)
    assert sum(r[k+" effect"] for k in ("Price", "Cost", "Volume")) == pytest.approx(r["GP change"])
    assert r["Gross profit"] == pytest.approx((60+p-.4*c)*(1+v/100))
    assert (r["Margin %"] is None) == (v == -100)


@pytest.mark.parametrize("args", [(0,5), (10,-2), (10,2,51), (10,2,0,float("nan")), (10,2,0,0,-101)])
def test_invalid_scenario(args):
    with pytest.raises(ValueError):
        simulate(*args)


def test_parity_and_losses():
    r = simulate(100, 50, 10)
    v = r["Volume change for GP parity %"]
    assert simulate(100, 50, 10, 0, v)["Gross profit"] == pytest.approx(50)
    assert simulate(100, 120)["Volume change for GP parity %"] is None
    assert simulate(100, 80, -30)["Volume change for GP parity %"] is None


def test_stress():
    df = pd.DataFrame({"Product ID": ["C","B","A"], "Product Name": ["c","b","a"],
                       "Gross_Profit": [-10.,20.,20.]})
    out = exposure(df, 50)
    assert out["Remaining GP"].tolist() == [20.,10.]
    assert out["Products affected"].tolist() == ["a","a, b"]
    assert exposure(df.head(1), 10).empty
    df.loc[0,"Gross_Profit"] = -45.
    assert exposure(df, 10)["GP decline %"].isna().all()


def test_matched_months():
    data = pd.DataFrame({"Period": ["2024-01","2024-02","2025-02"],
                         "Revenue": [999.,100.,200.], "Gross_Profit": [100.,50.,80.]})
    r = bridge(data)
    assert r["Months"] == "02"
    assert r["Revenue effect"] == pytest.approx(50)
    assert r["Margin effect"] == pytest.approx(-20)
    assert r["GP change"] == pytest.approx(30)
    assert bridge(data.iloc[[0,2]]) is None
    assert bridge(data.head(2)) is None
    data.loc[1,"Gross_Profit"] = -5
    assert bridge(data)["GP growth %"] is None
    data.loc[2,"Period"] = "2026-02"
    assert bridge(data) is None


def test_panel_controls():
    from streamlit.testing.v1 import AppTest
    def demo():
        import pandas as pd
        from src.ui.scenario_panels import price_panel, stress_panel, growth_panel
        frame = pd.DataFrame({"Product ID":["A"],"Product Name":["Sample"],
                              "Revenue":[100.],"Total_Cost":[50.],"Gross_Profit":[50.],
                              "Required Cost Reduction":[15.],"Small Sample Flag":[True]})
        price_panel(frame, 65)
        stress_panel(frame)
        growth_panel(pd.DataFrame({"Period":["2024-01","2025-01"],
                                    "Revenue":[100.,200.],"Gross_Profit":[50.,60.]}))
    page = AppTest.from_function(demo).run(timeout=30)
    assert not page.exception and len(page.dataframe) == 3
    page.slider(key="scenario_price").set_value(10).run(timeout=30)
    assert not page.exception and page.metric[0].value == "60.00"
    page.slider(key="scenario_volume").set_value(-100).run(timeout=30)
    assert not page.exception and page.metric[2].value == "Unavailable"
