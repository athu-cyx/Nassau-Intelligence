import streamlit as st

from src.release import synchronize

synchronize()

from src.config import APP_NAME, NAVIGATION

from src.data.loader import (
    PROCESSED_DATA,
    load_processed_data,
)

from src.data.validation import validate_cleaned_data

from src.ui.navigation import render_navigation

from src.ui.filters import (
    render_filters,
    apply_filters,
)

from src.ui.layout import (
    render_header,
    render_filter_context,
    render_footer,
)

from src.views.registry import PAGE_RENDERERS


st.set_page_config(
    page_title=APP_NAME,
    page_icon="N",
    layout="wide",
    initial_sidebar_state="auto",
)


@st.cache_data(show_spinner=False)
def get_dataset(file_signature):

    df = load_processed_data()

    validate_cleaned_data(df)

    return df


def main():

    try:

        stat = PROCESSED_DATA.stat()

        df = get_dataset(
            (stat.st_mtime_ns, stat.st_size)
        )

    except (OSError, ValueError) as error:

        st.error(
            "The validated financial dataset could not be loaded."
        )

        st.caption(type(error).__name__)

        return

    page = render_navigation()

    filters = render_filters(df)

    render_header(page)

    if filters is None:
        return

    filtered = apply_filters(
        df,
        filters,
    )

    render_filter_context(
        filtered,
        filters,
    )

    if filtered.empty:

        st.warning(
            "No records match the selected filters."
        )

        return

    renderer = PAGE_RENDERERS.get(page)

    if renderer is None:
        st.error("Dashboard module unavailable.")
        return

    if page in ("Executive Overview", "Product Profitability"):
        renderer(filtered, filters, full=df)
    else:
        renderer(filtered, filters)

    render_footer()


if __name__ == "__main__":
    main()
