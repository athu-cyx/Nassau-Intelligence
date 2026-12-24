import pandas as pd
from pathlib import Path
from src.ui.sparkline import monthly_sparkline


def make(months, values):
    return monthly_sparkline(pd.DataFrame({"Month": months, "Revenue": values}),
                             "Revenue", "#8CAEFF")


def test_sparse_trend():
    assert make(["2024-01"], [42]) == ""
    assert make(["2024-01", "2024-02"], [42, None]) == ""


def test_gap_in_trend():
    graph = make(["2024-01", "2024-03", "2024-04"], [30, 20, 40])
    assert 'd="M2.00,16.00 M132.67,29.00 L198.00,3.00"' in graph


def test_constant_trend():
    graph = make(["2024-12", "2025-01"], [10, 10])
    assert "M2.00,16.00 L198.00,16.00" in graph
    assert 'role="img"' in graph


def test_responsive_styles():
    css = (Path(__file__).resolve().parents[1]/"assets/styles/refinements.css").read_text(encoding="utf-8")
    assert "prefers-reduced-motion" in css
    assert "grid-template-columns: repeat(2" in css


def test_filtered_overview_trends():
    from streamlit.testing.v1 import AppTest
    path = Path(__file__).resolve().parents[1]/"app.py"
    app = AppTest.from_file(str(path)).run(timeout=45)
    assert not app.exception
    assert sum('class="ni-spark"' in m.value for m in app.markdown) == 4
    app.text_input(key="global_product_search").set_value("Kazookles").run(timeout=45)
    assert not app.exception
    assert app.metric[0].value == "1.21K"
    assert app.metric[0].proto.help == "1,205.75"
    app.text_input(key="global_product_search").set_value("no-such-product-324").run(timeout=45)
    assert not app.exception and not app.metric
