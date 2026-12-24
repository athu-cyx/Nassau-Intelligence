"""Verify search reset and dashboard navigation."""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app.py"


def dashboard():
    assert APP.is_file(), str(APP)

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


def search(app):
    return next(
        item for item in app.text_input
        if "product search" in item.label.lower()
    )


def reset(app):
    return next(
        item for item in app.button
        if "reset filters" in item.label.lower()
    )


def navigation(app):
    return next(
        item for item in app.radio
        if "navigation" in item.label.lower()
    )


def revenue(app):
    metric = next(
        item for item in app.metric
        if item.label.strip().lower() == "total revenue"
    )

    return float(
        re.sub(r"[^0-9.-]", "", str(metric.proto.help))
    )


def empty_result(app):
    messages = [
        str(item.value).lower()
        for item in list(app.warning) + list(app.info)
    ]

    return any("no records" in value for value in messages)


def test_product_search_reset_survives_navigation():
    app = dashboard()
    healthy(app)

    assert revenue(app) == pytest.approx(141783.63, abs=0.01)

    for query in ["[", "Wonka", "["]:
        old_key = search(app).key

        search(app).set_value(query).run()
        healthy(app)

        if query == "[":
            assert empty_result(app)
        else:
            assert 0 < revenue(app) < 141783.63

        reset(app).click().run()
        healthy(app)

        assert search(app).value == ""
        assert search(app).key != old_key
        assert not empty_result(app)

        assert revenue(app) == pytest.approx(
            141783.63, abs=0.01
        )

        for page in [
            "Product Profitability",
            "Strategic Recommendations",
            "Executive Overview",
        ]:
            navigation(app).set_value(page).run()
            healthy(app)

            assert navigation(app).value == page
            assert search(app).value == ""
            assert not empty_result(app)

        assert revenue(app) == pytest.approx(
            141783.63, abs=0.01
        )


def test_search_remains_active_until_explicit_reset():
    app = dashboard()
    healthy(app)

    search(app).set_value("Wonka").run()
    healthy(app)

    filtered = revenue(app)

    assert 0 < filtered < 141783.63

    navigation(app).set_value("Product Profitability").run()
    healthy(app)

    assert search(app).value == "Wonka"

    navigation(app).set_value("Executive Overview").run()
    healthy(app)

    assert revenue(app) == pytest.approx(filtered, abs=0.01)

    reset(app).click().run()
    healthy(app)

    assert search(app).value == ""
    assert revenue(app) == pytest.approx(141783.63, abs=0.01)


def test_repeated_reset_is_stable():
    app = dashboard()
    healthy(app)

    for _ in range(3):
        reset(app).click().run()
        healthy(app)

        assert search(app).value == ""
        assert not empty_result(app)

        assert revenue(app) == pytest.approx(
            141783.63, abs=0.01
        )
