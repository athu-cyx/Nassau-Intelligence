from datetime import date

import pytest

from streamlit.testing.v1 import AppTest

from src.data.loader import ROOT, load_processed_data

from src.config import NAVIGATION

from src.analytics.kpis import calculate_kpis

from src.ui.filters import (
    DashboardFilters,
    apply_filters,
)

from src.ui.components import format_number


@pytest.fixture(scope="module")
def df():

    return load_processed_data()


def full_filters(**kwargs):

    values = {
        "start_date": date(2024, 1, 2),
        "end_date": date(2025, 12, 31),
    }

    values.update(kwargs)

    return DashboardFilters(**values)


def launch_app():

    app = AppTest.from_file(
        str(ROOT / "app.py"),
        default_timeout=60,
    )

    return app.run()


def test_full_dataset_filter(df):

    result = apply_filters(
        df,
        full_filters(),
    )

    assert len(result) == len(df)


def test_division_filter(df):

    result = apply_filters(
        df,
        full_filters(division="Chocolate"),
    )

    assert not result.empty

    assert set(result["Division"]) == {"Chocolate"}


def test_product_search(df):

    result = apply_filters(
        df,
        full_filters(product_search="kazookles"),
    )

    assert not result.empty

    assert set(result["Product Name"]) == {"Kazookles"}


def test_product_id_search(df):

    product_id = df.iloc[0]["Product ID"]

    result = apply_filters(
        df,
        full_filters(product_search=product_id),
    )

    assert not result.empty

    assert set(result["Product ID"]) == {product_id}


def test_literal_search(df):

    result = apply_filters(
        df,
        full_filters(product_search="["),
    )

    assert result.empty


def test_date_filter(df):

    filters = DashboardFilters(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
    )

    result = apply_filters(df, filters)

    assert not result.empty

    assert result["Order Date"].dt.year.eq(2024).all()


def test_invalid_date_range(df):

    with pytest.raises(ValueError):

        apply_filters(
            df,
            DashboardFilters(
                start_date=date(2025, 1, 1),
                end_date=date(2024, 1, 1),
            ),
        )


def test_threshold_preserves_records(df):

    result = apply_filters(
        df,
        full_filters(margin_threshold=100),
    )

    assert len(result) == len(df)


def test_number_formatting():

    assert format_number(141783.63) == "141,783.63"

    assert format_number(65.91, suffix="%") == "65.91%"

    assert format_number(None) == "Unavailable"


def test_navigation_count():

    assert len(NAVIGATION) == 8


def test_application_startup():

    app = launch_app()

    assert not app.exception

    assert len(app.metric) == 9

    titles = [item.value for item in app.title]

    assert "Nassau Intelligence" in titles


def test_actual_dashboard_revenue(df):

    app = launch_app()

    assert not app.exception

    metrics = {
        item.label: item.proto.help if item.label == "Total Revenue" else item.value
        for item in app.metric
    }

    expected = calculate_kpis(df)

    assert metrics["Total Revenue"] == format_number(
        expected["total_revenue"]
    )


def test_dashboard_division_filter(df):

    app = launch_app()

    app.sidebar.selectbox[0].set_value(
        "Chocolate"
    ).run()

    assert not app.exception

    metrics = {
        item.label: item.proto.help if item.label == "Total Revenue" else item.value
        for item in app.metric
    }

    expected = df.loc[
        df["Division"].eq("Chocolate"),
        "Sales",
    ].sum()

    assert metrics["Total Revenue"] == format_number(
        expected
    )


def test_dashboard_product_search():

    app = launch_app()

    app.sidebar.text_input[0].set_value(
        "Kazookles"
    ).run()

    assert not app.exception

    metrics = {
        item.label: item.proto.help if item.label == "Total Revenue" else item.value
        for item in app.metric
    }

    assert metrics["Products"] == "1"

    assert metrics["Gross Margin"] == "7.69%"


def test_dashboard_threshold():

    app = launch_app()

    app.sidebar.slider[0].set_value(
        20.0
    ).run()

    assert not app.exception

    metrics = {
        item.label: item.proto.help if item.label == "Total Revenue" else item.value
        for item in app.metric
    }

    assert metrics["Below Target"] == "1/15"


def test_dashboard_empty_result():

    app = launch_app()

    app.sidebar.text_input[0].set_value(
        "Nonexistent Product XYZ"
    ).run()

    assert not app.exception

    assert any(
        "No records match" in item.value
        for item in app.warning
    )


def test_dashboard_navigation():

    app = launch_app()

    app.sidebar.radio[0].set_value(
        "Product Profitability"
    ).run()

    assert not app.exception

    assert any(
        "Product Profitability" == item.value
        for item in app.header
    )

    assert len(app.metric) >= 4
    assert len(app.dataframe) >= 1
