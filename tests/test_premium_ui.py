import xml.etree.ElementTree as ET

from streamlit.testing.v1 import AppTest

from src.data.loader import ROOT
from src.views.registry import PAGE_RENDERERS


def test_brand_logo():

    logo = ROOT / "assets/branding/logo.svg"

    assert logo.is_file()

    root = ET.parse(logo).getroot()

    assert root.tag.endswith("svg")

    assert root.attrib["viewBox"] == "0 0 64 64"


def test_premium_stylesheet():

    path = ROOT / "assets/styles/premium.css"

    assert path.is_file()

    css = path.read_text(encoding="utf-8")

    assert "@keyframes ni-card-enter" in css

    assert "@keyframes ni-panel-enter" in css

    assert "prefers-reduced-motion" in css

    assert "max-width: 650px" in css

    assert "ni-context" in css


def test_all_dashboard_pages_preserved():

    assert len(PAGE_RENDERERS) == 8


def test_premium_application_rendering():

    app = AppTest.from_file(
        str(ROOT / "app.py"),
        default_timeout=120,
    ).run()

    assert not app.exception
    assert not app.error

    assert len(app.metric) == 9

    markup = "\n".join(
        element.value
        for element in app.markdown
        if isinstance(element.value, str)
    )

    assert "@keyframes ni-card-enter" in markup

    assert 'class="ni-context"' in markup

    assert "Nassau Intelligence" in markup

    metrics = {
        item.label: item.value
        for item in app.metric
    }

    assert metrics["Total Revenue"] == "141.78K"
    assert app.metric[0].proto.help == "141,783.63"

    assert metrics["Gross Profit"] == "93.44K"
    assert app.metric[1].proto.help == "93,442.80"

    assert metrics["Gross Margin"] == "65.91%"
