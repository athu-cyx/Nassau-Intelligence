"""Exercise both themes and the two incompatible interfaces seen on a warm deploy."""
import json
import subprocess
import sys

from streamlit.testing.v1 import AppTest
from src.config import NAVIGATION
from src.data.loader import ROOT


def test_recover_pre_release_imports():
    subprocess.run([sys.executable, "-c", """
from inspect import signature
from src.analytics import priority
from src.views import products
from src.ui import navigation
from src.release import synchronize
del priority.assess
del navigation.NAV_BUILD
products.render_products = lambda df, filters: None
synchronize()
from src.analytics.recommendations import assess
assert assess is priority.assess
signature(products.render_products).bind(None, None, full=None)
assert navigation.NAV_BUILD == "NI-R2"
synchronize()
assert assess is priority.assess
"""], cwd=ROOT, check=True, timeout=90)


def test_all_pages_theme_and_chart_reset():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90).run()
    for light in (False, True):
        app.toggle(key="ni_day").set_value(light).run()
        for page, expected in zip(NAVIGATION, (5, 6, 6, 7, 4, 8, 7, 1), strict=True):
            app.sidebar.radio[0].set_value(page).run()
            assert not app.exception and not app.error, page
            assert app.toggle(key="ni_day").value == light
            mini = [m.value for m in app.markdown if 'class="ni-mini ' in m.value]
            assert len(mini) == {"Executive Overview":5, "Cost & Margin Diagnostics":7,
                                 "Profit Concentration":8}.get(page,4), page
            assert all('<svg role="img"' in plot for plot in mini)
            charts = app.get("plotly_chart")
            assert len(charts) == expected, page
            for chart in charts:
                assert json.loads(chart.proto.spec)["data"], page
    app.sidebar.radio[0].set_value("Executive Overview").run()
    app.sidebar.text_input[0].set_value("Kazookles").run()
    old = [c.proto.id for c in app.get("plotly_chart")]
    next(b for b in app.button if b.label == "Restore charts").click().run()
    assert app.sidebar.text_input[0].value == "Kazookles"
    assert old and not set(old).intersection(c.proto.id for c in app.get("plotly_chart"))
    next(b for b in app.button if b.label == "Reset filters").click().run()
    assert app.sidebar.text_input[0].value == ""
    assert app.sidebar.slider[0].value == 65
    assert not app.exception and not app.error
