import math

import numpy as np
import pandas as pd

from src.analytics.kpis import product_kpis


ALLOWED_METRICS = {
    "Revenue",
    "Gross_Profit",
}


def validate_pareto_threshold(threshold):

    threshold = float(threshold)

    if not math.isfinite(threshold):
        raise ValueError("Threshold must be finite.")

    if not 0 < threshold <= 100:
        raise ValueError(
            "Threshold must be greater than zero and at most 100."
        )

    return threshold


def build_pareto_table(
    products,
    metric="Revenue",
    threshold=80,
):

    threshold = validate_pareto_threshold(threshold)

    if metric not in ALLOWED_METRICS:
        raise ValueError(
            f"Unsupported Pareto metric: {metric}"
        )

    required = {
        "Product ID",
        "Product Name",
        metric,
    }

    if not required.issubset(products.columns):
        raise ValueError("Missing required product columns.")

    result = products.copy()

    if result["Product ID"].duplicated().any():
        raise ValueError("Duplicate product IDs.")

    values = pd.to_numeric(
        result[metric],
        errors="raise",
    )

    if not np.isfinite(
        values.to_numpy(dtype=float)
    ).all():
        raise ValueError("Non-finite financial values.")

    if metric == "Revenue" and values.lt(0).any():
        raise ValueError("Revenue cannot be negative.")

    result[metric] = values

    result = result.sort_values(
        [metric, "Product ID"],
        ascending=[False, True],
    ).reset_index(drop=True)

    result["Pareto Rank"] = np.arange(
        1, len(result) + 1
    )

    # Negative-profit products are retained.
    # Profit concentration uses the positive-profit pool
    # when loss-making products are present.

    result["Concentration Value"] = (
        result[metric].clip(lower=0)
    )

    total = float(
        result["Concentration Value"].sum()
    )

    result["Individual Contribution (%)"] = np.nan
    result["Cumulative Contribution (%)"] = np.nan
    result["Core Contributor"] = False

    result["Concentration Status"] = (
        "Unavailable"
    )

    if result.empty or total <= 0:
        return result

    result["Individual Contribution (%)"] = (
        result["Concentration Value"]
        / total
        * 100
    )

    result["Cumulative Contribution (%)"] = (
        result["Individual Contribution (%)"]
        .cumsum()
        .clip(upper=100)
    )

    reached = np.flatnonzero(
        result["Cumulative Contribution (%)"]
        .to_numpy(dtype=float)
        >= threshold - 1e-9
    )

    if len(reached) == 0:
        raise ValueError(
            "Concentration threshold could not be reached."
        )

    boundary = int(reached[0])

    result.loc[
        :boundary,
        "Core Contributor",
    ] = True

    result["Concentration Status"] = np.where(
        result["Core Contributor"],
        "Core Contributor",
        "Remaining Portfolio",
    )

    if metric == "Gross_Profit":

        result.loc[
            result[metric].lt(0),
            "Concentration Status",
        ] = "Loss Making"

    return result


def concentration_index(table):

    shares = (
        table["Individual Contribution (%)"]
        .dropna()
        .astype(float)
    )

    if shares.empty:
        return None

    # HHI on a 0 to 10,000 scale.
    # This measures internal portfolio concentration,
    # not external market competition.

    return float(
        np.square(shares).sum()
    )


def concentration_summary(
    table,
    metric,
    threshold=80,
):

    threshold = validate_pareto_threshold(threshold)

    total_products = int(len(table))

    total_metric = float(
        table[metric].sum()
    )

    concentration_total = float(
        table["Concentration Value"].sum()
    )

    available = concentration_total > 0

    negative_products = int(
        table[metric].lt(0).sum()
    )

    core = table.loc[
        table["Core Contributor"]
    ]

    core_count = (
        int(len(core))
        if available
        else None
    )

    def top_share(count):

        if not available:
            return None

        return float(
            table.head(count)[
                "Individual Contribution (%)"
            ].sum()
        )

    hhi = concentration_index(table)

    return {
        "metric": metric,

        "threshold_percent": threshold,

        "available": available,

        "total_products": total_products,

        "total_metric": total_metric,

        "concentration_base": concentration_total,

        "concentration_basis": (
            "Positive gross-profit pool"
            if metric == "Gross_Profit"
            else "Total revenue"
        ),

        "negative_value_products":
            negative_products,

        "negative_value_total": float(
            table.loc[
                table[metric].lt(0),
                metric,
            ].sum()
        ),

        "required_products": core_count,

        "required_products_percent": (
            core_count / total_products * 100
            if available and total_products
            else None
        ),

        "core_contribution_percent": (
            float(
                core[
                    "Individual Contribution (%)"
                ].sum()
            )
            if available
            else None
        ),

        "core_products": (
            core["Product Name"].tolist()
        ),

        "top_1_contribution_percent":
            top_share(1),

        "top_3_contribution_percent":
            top_share(3),

        "top_5_contribution_percent":
            top_share(5),

        "hhi": hhi,

        "effective_product_count": (
            10000 / hhi
            if hhi is not None and hhi > 0
            else None
        ),
    }


def analyze_concentration(df, threshold=80):

    threshold = validate_pareto_threshold(
        threshold
    )

    products = product_kpis(df)

    revenue = build_pareto_table(
        products,
        "Revenue",
        threshold,
    )

    profit = build_pareto_table(
        products,
        "Gross_Profit",
        threshold,
    )

    summary = {
        "revenue": concentration_summary(
            revenue,
            "Revenue",
            threshold,
        ),

        "profit": concentration_summary(
            profit,
            "Gross_Profit",
            threshold,
        ),
    }

    return revenue, profit, summary


def dependency_indicators(summary):

    rows = []

    for key, label in [
        ("revenue", "Revenue"),
        ("profit", "Gross Profit"),
    ]:

        values = summary[key]

        rows.append(
            {
                "Metric": label,

                "Threshold (%)":
                    values["threshold_percent"],

                "Total Products":
                    values["total_products"],

                "Core Products":
                    values["required_products"],

                "Core Products (%)":
                    values["required_products_percent"],

                "Core Contribution (%)":
                    values["core_contribution_percent"],

                "Top 1 Contribution (%)":
                    values["top_1_contribution_percent"],

                "Top 3 Contribution (%)":
                    values["top_3_contribution_percent"],

                "Top 5 Contribution (%)":
                    values["top_5_contribution_percent"],

                "HHI":
                    values["hhi"],

                "Effective Product Count":
                    values["effective_product_count"],

                "Concentration Basis":
                    values["concentration_basis"],
            }
        )

    return pd.DataFrame(rows)
