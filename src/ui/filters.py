from dataclasses import dataclass
from datetime import date

import pandas as pd
import streamlit as st

from src.config import DEFAULT_MARGIN_THRESHOLD


FILTER_KEYS = [
    "global_date_range",
    "global_division",
    "global_product_search",
    "global_margin_threshold",
]


@dataclass(frozen=True)
class DashboardFilters:

    start_date: date
    end_date: date
    division: str = "All divisions"
    product_search: str = ""
    margin_threshold: float = DEFAULT_MARGIN_THRESHOLD


def apply_filters(df, filters):

    start = pd.Timestamp(filters.start_date)

    end = pd.Timestamp(filters.end_date)

    if start > end:
        raise ValueError(
            "Start date cannot be after end date."
        )

    mask = df["Order Date"].between(
        start,
        end + pd.Timedelta(days=1) - pd.Timedelta(nanoseconds=1),
    )

    if filters.division != "All divisions":

        mask &= df["Division"].eq(
            filters.division
        )

    query = filters.product_search.strip()

    if query:

        product_match = (
            df["Product Name"].str.contains(
                query,
                case=False,
                regex=False,
                na=False,
            )
            |
            df["Product ID"].str.contains(
                query,
                case=False,
                regex=False,
                na=False,
            )
        )

        mask &= product_match

    # The margin threshold is a diagnostic target.
    # It must not silently remove low-margin records.

    return df.loc[mask].copy()


def reset_filters():

    for key in FILTER_KEYS:
        st.session_state.pop(key, None)



def _nassau_reset_callback(callback=None):
    """Preserve existing reset logic and refresh search identity."""
    def reset(*args, **kwargs):
        generation = st.session_state.get(
            "_nassau_search_generation", 0
        ) + 1

        if callback is not None:
            callback(*args, **kwargs)

        st.session_state["_nassau_search_generation"] = generation
        st.session_state["ni_charts"] = st.session_state.get("ni_charts",0)+1

    return reset


def _nassau_search_key(original_key=None):
    """Keep the current widget until an explicit reset."""
    generation = st.session_state.get(
        "_nassau_search_generation", 0
    )

    if generation == 0:
        return original_key

    return f"nassau_product_search_{generation}"



def _nassau_global_key(name, original_key=None):
    """Refresh global filter widgets after an explicit reset."""
    generation = st.session_state.get(
        "_nassau_search_generation", 0
    )

    if generation == 0:
        return original_key

    return f"nassau_global_{name}_{generation}"


def render_filters(df):

    first_date = df["Order Date"].min().date()
    last_date = df["Order Date"].max().date()

    divisions = [
        "All divisions"
    ] + sorted(
        df["Division"].dropna().unique().tolist()
    )

    with st.sidebar:

        st.divider()

        st.subheader("Global filters")

        st.button(
            "Reset filters",
            on_click=_nassau_reset_callback(reset_filters),
        )

        date_range = st.date_input(
            "Order date range",
            value=(first_date, last_date),
            min_value=first_date,
            max_value=last_date,
            key=_nassau_global_key("date", "global_date_range"),
        )

        division = st.selectbox(
            "Division",
            options=divisions,
            key=_nassau_global_key("division", "global_division"),
        )

        product = st.text_input(
            "Product search",
            placeholder="Product name or ID",
            key=_nassau_search_key("global_product_search"),
        )

        threshold = st.slider(
            "Margin risk threshold (%)",
            min_value=0.0,
            max_value=100.0,
            value=DEFAULT_MARGIN_THRESHOLD,
            step=0.5,
            key=_nassau_global_key("threshold", "global_margin_threshold"),
        )

        st.caption(
            "The margin target flags products for review. "
            "It does not exclude financial records."
        )

    if not isinstance(date_range, (tuple, list)):
        date_range = (date_range,)

    if len(date_range) != 2:

        st.info(
            "Select both a start date and an end date."
        )

        return None

    return DashboardFilters(
        start_date=date_range[0],
        end_date=date_range[1],
        division=division,
        product_search=product,
        margin_threshold=threshold,
    )
