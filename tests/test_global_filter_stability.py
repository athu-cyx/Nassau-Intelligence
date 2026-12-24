"""Global filter reset and navigation regression tests."""

import re
from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app.py"


def dashboard():
    return AppTest.from_file(
        str(APP),
        default_timeout=90,
    ).run()


def healthy(app):
    errors = [
        str(item.value)
        for item in list(app.exception) + list(app.error)
    ]
    assert not errors, errors


def find(items, label):
    return next(
        item for item in items
        if label.casefold() in item.label.casefold()
    )


def division(app):
    return find(app.selectbox, "division")


def threshold(app):
    return find(app.slider, "margin")


def search(app):
    return find(app.text_input, "product search")


def dates(app):
    return find(app.date_input, "order date")


def reset(app):
    return find(app.button, "reset filters")


def navigation(app):
    return find(app.radio, "navigation")


def metric(app, label):
    item = next(
        item for item in app.metric
        if item.label.strip().casefold() == label.casefold()
    )

    return float(
        re.sub(r"[^0-9.-]", "", str(item.proto.help or item.value))
    )


def state(app):
    return (
        tuple(dates(app).value),
        division(app).value,
        search(app).value,
        float(threshold(app).value),
    )


def keys(app):
    return (
        dates(app).key,
        division(app).key,
        search(app).key,
        threshold(app).key,
    )


def verify_financial_baseline(app):
    assert metric(app, "Total Revenue") == pytest.approx(
        141783.63, abs=0.01
    )

    assert metric(app, "Gross Profit") == pytest.approx(
        93442.80, abs=0.01
    )

    assert metric(app, "Units Sold") == 38654


def test_combined_reset_and_navigation():
    app = dashboard()
    healthy(app)

    baseline = state(app)
    original_keys = keys(app)

    verify_financial_baseline(app)

    assert baseline[2] == ""
    assert baseline[3] == 65.0

    division(app).select("Sugar").run()
    healthy(app)

    assert division(app).value == "Sugar"

    assert metric(app, "Total Revenue") == pytest.approx(
        427.48, abs=0.01
    )

    dates(app).set_value(
        (date(2025, 1, 2), date(2025, 12, 31))
    ).run()

    healthy(app)

    threshold(app).set_value(65.5).run()
    healthy(app)

    assert tuple(dates(app).value) == (
        date(2025, 1, 2), date(2025, 12, 31)
    )

    assert threshold(app).value == 65.5

    search(app).set_value("Nerds").run()
    healthy(app)

    assert search(app).value == "Nerds"

    reset(app).click().run()
    healthy(app)

    assert state(app) == baseline
    verify_financial_baseline(app)

    refreshed = keys(app)

    assert all(
        old != new
        for old, new in zip(original_keys, refreshed)
    )

    pages = [
        "Product Profitability",
        "Division Performance",
        "Cost & Margin Diagnostics",
        "Profit Concentration",
        "Margin Trends & Volatility",
        "Factory & Regional Insights",
        "Strategic Recommendations",
        "Executive Overview",
    ]

    for page in pages:
        navigation(app).set_value(page).run()
        healthy(app)

        assert navigation(app).value == page
        assert state(app) == baseline
        assert keys(app) == refreshed

    verify_financial_baseline(app)


def test_filters_persist_without_reset():
    app = dashboard()
    healthy(app)

    division(app).select("Sugar").run()
    threshold(app).set_value(70.0).run()

    healthy(app)

    selected = state(app)

    navigation(app).set_value(
        "Product Profitability"
    ).run()

    healthy(app)
    assert state(app) == selected

    navigation(app).set_value(
        "Executive Overview"
    ).run()

    healthy(app)
    assert state(app) == selected

    assert metric(app, "Total Revenue") == pytest.approx(
        427.48, abs=0.01
    )


def test_repeated_global_resets():
    app = dashboard()
    healthy(app)

    baseline = state(app)

    for target in [40.0, 80.0, 100.0]:
        threshold(app).set_value(target).run()
        healthy(app)

        assert threshold(app).value == target

        previous = keys(app)

        reset(app).click().run()
        healthy(app)

        assert state(app) == baseline

        assert all(
            old != new
            for old, new in zip(previous, keys(app))
        )

        verify_financial_baseline(app)
