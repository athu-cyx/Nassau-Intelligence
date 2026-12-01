import math

import numpy as np
import pandas as pd

from src.data.loader import ROOT

from src.analytics.kpis import (
    calculate_group_kpis,
    calculate_kpis,
)


def load_factory_locations():

    path = ROOT / "data/reference/factories.csv"

    if not path.is_file():
        raise FileNotFoundError(path)

    factories = pd.read_csv(
        path,
        encoding="utf-8-sig",
    )

    required = {"Factory", "Latitude", "Longitude"}

    if not required.issubset(factories.columns):
        raise ValueError("Invalid factory reference columns.")

    factories["Factory"] = (
        factories["Factory"].astype("string").str.strip()
    )

    if (
        factories["Factory"].isna().any()
        or factories["Factory"].eq("").any()
        or factories["Factory"].duplicated().any()
    ):
        raise ValueError("Invalid or duplicate factory names.")

    for column in ["Latitude", "Longitude"]:

        factories[column] = pd.to_numeric(
            factories[column],
            errors="raise",
        )

    if not factories["Latitude"].between(-90, 90).all():
        raise ValueError("Invalid factory latitude.")

    if not factories["Longitude"].between(-180, 180).all():
        raise ValueError("Invalid factory longitude.")

    return factories


def validate_dependency_threshold(threshold):

    threshold = float(threshold)

    if (
        not math.isfinite(threshold)
        or not 0 < threshold <= 100
    ):
        raise ValueError(
            "Dependency threshold must be above 0 and at most 100."
        )

    return threshold


def location_performance(
    df,
    group_columns,
    dependency_threshold=20,
):

    threshold = validate_dependency_threshold(
        dependency_threshold
    )

    if isinstance(group_columns, str):
        group_columns = [group_columns]

    result = calculate_group_kpis(
        df,
        group_columns,
    )

    portfolio = calculate_kpis(df)

    portfolio_margin = portfolio["gross_margin_percent"]

    result["Margin Gap (pp)"] = (
        result["Gross Margin (%)"] - portfolio_margin
        if portfolio_margin is not None
        else np.nan
    )

    result["Contribution Gap (pp)"] = (
        result["Profit Contribution (%)"]
        - result["Revenue Contribution (%)"]
    )

    result["Revenue Dependency Flag"] = (
        result["Revenue Contribution (%)"]
        .ge(threshold)
        .fillna(False)
    )

    result["Margin Review Flag"] = (
        result["Margin Gap (pp)"]
        .lt(-1e-8)
        .fillna(False)
        | result["Gross_Profit"].lt(0)
    )

    result["Financial Status"] = np.select(
        [
            result["Gross_Profit"].lt(0),
            result["Margin Review Flag"],
        ],
        [
            "Loss Making",
            "Margin Review",
        ],
        default="Meets Portfolio Baseline",
    )

    return result.sort_values(
        ["Revenue"] + list(group_columns),
        ascending=[False] + [True] * len(group_columns),
    ).reset_index(drop=True)


def factory_performance(df, dependency_threshold=20):

    locations = load_factory_locations()

    result = location_performance(
        df,
        ["Factory"],
        dependency_threshold,
    )

    product_counts = (
        df.groupby(
            "Factory",
            observed=True,
            dropna=False,
        )["Product ID"]
        .nunique()
        .reset_index(name="Product Count")
    )

    result = result.merge(
        product_counts,
        on="Factory",
        how="left",
        validate="one_to_one",
    )

    result = result.merge(
        locations,
        on="Factory",
        how="left",
        validate="one_to_one",
    )

    result["Location Available"] = (
        result["Latitude"].notna()
        & result["Longitude"].notna()
    )

    return result


def region_performance(df, dependency_threshold=20):

    return location_performance(
        df,
        ["Region"],
        dependency_threshold,
    )


def state_performance(df, dependency_threshold=20):

    result = location_performance(
        df,
        ["Country/Region", "State/Province"],
        dependency_threshold,
    )

    result["Location"] = (
        result["State/Province"].astype("string")
        + ", "
        + result["Country/Region"].astype("string")
    )

    return result


def country_performance(df, dependency_threshold=20):

    return location_performance(
        df,
        ["Country/Region"],
        dependency_threshold,
    )


def concentration_metrics(table, level):

    shares = (
        table["Revenue Contribution (%)"]
        .dropna()
        .sort_values(ascending=False)
    )

    result = {
        "Level": level,
        "Locations": int(len(table)),
        "Top 1 Revenue Share (%)": None,
        "Top 3 Revenue Share (%)": None,
        "Locations Required for 80% Revenue": None,
        "Revenue HHI": None,
        "Effective Location Count": None,
    }

    if shares.empty or shares.sum() <= 0:
        return result

    cumulative = shares.cumsum().to_numpy()

    crossing = np.flatnonzero(
        cumulative >= 80 - 1e-9
    )

    hhi = float(np.square(shares).sum())

    result.update({
        "Top 1 Revenue Share (%)": float(shares.iloc[0]),
        "Top 3 Revenue Share (%)": float(shares.head(3).sum()),

        "Locations Required for 80% Revenue": (
            int(crossing[0] + 1)
            if len(crossing)
            else None
        ),

        "Revenue HHI": hhi,

        "Effective Location Count": (
            10000 / hhi
            if hhi > 0
            else None
        ),
    })

    return result


def top_location(table, metric, label_column):

    valid = table.dropna(subset=[metric])

    if valid.empty:
        return None

    row = valid.loc[valid[metric].idxmax()]

    return {
        "name": str(row[label_column]),
        "value": float(row[metric]),
    }


def analyze_geography(df, dependency_threshold=20):

    threshold = validate_dependency_threshold(
        dependency_threshold
    )

    factories = factory_performance(df, threshold)
    regions = region_performance(df, threshold)
    states = state_performance(df, threshold)
    countries = country_performance(df, threshold)

    concentration = pd.DataFrame([
        concentration_metrics(factories, "Factory"),
        concentration_metrics(regions, "Region"),
        concentration_metrics(states, "State/Province"),
        concentration_metrics(countries, "Country"),
    ])

    tables = {
        "factory_performance": factories,
        "region_performance": regions,
        "state_performance": states,
        "country_performance": countries,
        "geographical_concentration": concentration,
    }

    summary = {
        "total_factories": int(len(factories)),
        "total_regions": int(len(regions)),
        "total_states": int(len(states)),
        "total_countries": int(len(countries)),

        "dependency_threshold_percent": threshold,

        "highest_revenue_factory": top_location(
            factories, "Revenue", "Factory"
        ),

        "highest_profit_factory": top_location(
            factories, "Gross_Profit", "Factory"
        ),

        "highest_margin_factory": top_location(
            factories, "Gross Margin (%)", "Factory"
        ),

        "highest_revenue_region": top_location(
            regions, "Revenue", "Region"
        ),

        "highest_profit_region": top_location(
            regions, "Gross_Profit", "Region"
        ),

        "highest_revenue_state": top_location(
            states, "Revenue", "Location"
        ),

        "highest_margin_region": top_location(
            regions, "Gross Margin (%)", "Region"
        ),

        "dependency_flagged_regions": (
            regions.loc[
                regions["Revenue Dependency Flag"],
                "Region",
            ].tolist()
        ),

        "margin_review_regions": (
            regions.loc[
                regions["Margin Review Flag"],
                "Region",
            ].tolist()
        ),

        "dependency_flagged_states": (
            states.loc[
                states["Revenue Dependency Flag"],
                "Location",
            ].tolist()
        ),

        "mapped_factories": int(
            factories["Location Available"].sum()
        ),

        "unmapped_order_lines": int(
            df["Factory"].isna().sum()
        ),
    }

    return tables, summary
