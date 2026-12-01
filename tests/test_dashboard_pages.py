import pytest

from streamlit.testing.v1 import AppTest

from src.config import NAVIGATION

from src.data.loader import ROOT, load_processed_data

from src.views.registry import PAGE_RENDERERS

from src.analytics.recommendations import (
    build_recommendations,
)


def launch_app():

    return AppTest.from_file(
        str(ROOT / "app.py"),
        default_timeout=120,
    ).run()


def test_all_pages_registered():

    assert set(PAGE_RENDERERS) == set(NAVIGATION)

    assert len(PAGE_RENDERERS) == 8

    assert all(
        callable(renderer)
        for renderer in PAGE_RENDERERS.values()
    )


@pytest.mark.parametrize("page", list(NAVIGATION))
def test_dashboard_page(page):

    app = launch_app()

    assert not app.exception

    app.sidebar.radio[0].set_value(page).run()

    assert not app.exception
    assert not app.error

    assert any(
        header.value == page
        for header in app.header
    )

    assert len(app.metric) >= 4

    assert len(app.dataframe) >= 1

    assert not any(
        "next development stage" in item.value
        for item in app.info
    )


@pytest.mark.parametrize(
    "page",
    [
        "Product Profitability",
        "Division Performance",
        "Cost & Margin Diagnostics",
        "Profit Concentration",
        "Margin Trends & Volatility",
        "Factory & Regional Insights",
        "Strategic Recommendations",
    ],
)
def test_filtered_page(page):

    app = launch_app()

    app.sidebar.text_input[0].set_value(
        "Kazookles"
    ).run()

    app.sidebar.radio[0].set_value(page).run()

    assert not app.exception
    assert not app.error

    assert len(app.metric) >= 4


def test_recommendation_evidence():

    df = load_processed_data()

    recommendations = build_recommendations(
        df,
        margin_threshold=65,
    )

    assert not recommendations.empty

    assert recommendations["Evidence"].str.len().gt(0).all()

    assert recommendations[
        "Recommended Action"
    ].str.len().gt(0).all()

    assert "Kazookles" in set(
        recommendations["Entity"]
    )


def test_empty_recommendations():

    df = load_processed_data().iloc[0:0]

    result = build_recommendations(df)

    assert result.empty


def test_recommendation_priority():

    df = load_processed_data()

    result = build_recommendations(df)

    assert set(result["Priority"]).issubset({
        "Critical",
        "High",
        "Medium",
        "Monitor",
    })


def test_missing_product_on_dashboard():

    app = launch_app()

    app.sidebar.radio[0].set_value(
        "Product Profitability"
    ).run()

    app.sidebar.text_input[0].set_value(
        "Nonexistent Product XYZ"
    ).run()

    assert not app.exception

    assert any(
        "No records match" in item.value
        for item in app.warning
    )