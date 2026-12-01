import numpy as np
import pandas as pd

from src.analytics.kpis import calculate_kpis
from src.analytics.profitability import analyze_products


TOLERANCE = 1e-8


def diagnostic_recommendation(row):

    if row["Gross_Profit"] < 0:
        return "Investigate gross losses urgently."

    if row["Portfolio Review Flag"]:
        return (
            "Review product demand, pricing, manufacturing "
            "cost and portfolio viability."
        )

    if row["Repricing Review Flag"]:
        return (
            "Evaluate pricing, discounts and "
            "manufacturing cost reduction."
        )

    if row["Small Sample Flag"]:
        return (
            "Monitor performance and collect more observations."
        )

    return "Maintain and monitor current financial performance."


def analyze_cost_structure(df, margin_threshold=None):

    products, thresholds = analyze_products(
        df,
        margin_threshold,
    )

    target = thresholds["margin_threshold"]

    overall = calculate_kpis(df)

    metadata = {
        "margin_threshold": target,
        "portfolio_margin":
            overall["gross_margin_percent"],
        "portfolio_cost_ratio":
            overall["cost_ratio_percent"],
        "threshold_source":
            thresholds["margin_threshold_source"],
        "revenue_threshold":
            thresholds["revenue_threshold"],
    }

    boolean_columns = [
        "Cost Heavy Flag",
        "Margin Poor Flag",
        "Repricing Review Flag",
        "Cost Negotiation Flag",
        "Portfolio Review Flag",
    ]

    numeric_columns = [
        "Margin Shortfall (pp)",
        "Cost Ratio Gap (pp)",
        "Maximum Target Cost",
        "Required Cost Reduction",
        "Required Cost Reduction (%)",
        "Target Revenue at Current Cost",
        "Required Revenue Increase",
        "Required Revenue Increase (%)",
    ]

    if products.empty:

        for column in boolean_columns:
            products[column] = pd.Series(dtype="bool")

        for column in numeric_columns:
            products[column] = pd.Series(dtype="float64")

        products["Risk Level"] = pd.Series(dtype="string")
        products["Diagnostic Recommendation"] = pd.Series(
            dtype="string"
        )

        return products, metadata

    target_fraction = target / 100

    products["Margin Shortfall (pp)"] = (
        target - products["Gross Margin (%)"]
    ).clip(lower=0)

    products["Cost Ratio Gap (pp)"] = (
        products["Cost Ratio (%)"]
        - metadata["portfolio_cost_ratio"]
    )

    products["Cost Heavy Flag"] = (
        products["Cost Ratio Gap (pp)"].gt(TOLERANCE)
    )

    products["Margin Poor Flag"] = (
        products["Margin Shortfall (pp)"].gt(TOLERANCE)
    )

    products["Repricing Review Flag"] = (
        products["Margin Poor Flag"]
    )

    products["Cost Negotiation Flag"] = (
        products["Cost Heavy Flag"]
        & products["Margin Poor Flag"]
    )

    products["Portfolio Review Flag"] = (
        products["Margin Poor Flag"]
        & products["Low Sales Low Profit"]
    )

    # Cost reduction scenario:
    # Revenue remains unchanged.

    products["Maximum Target Cost"] = (
        products["Revenue"] * (1 - target_fraction)
    )

    products["Required Cost Reduction"] = (
        products["Total_Cost"]
        - products["Maximum Target Cost"]
    ).clip(lower=0)

    products["Required Cost Reduction (%)"] = (
        products["Required Cost Reduction"]
        / products["Total_Cost"].where(
            products["Total_Cost"].gt(0),
            np.nan,
        )
        * 100
    )

    # Revenue increase scenario:
    # Manufacturing cost and volume remain unchanged.
    # A 100 percent margin cannot be reached at finite
    # revenue when manufacturing cost is positive.

    if target < 100:

        required_revenue = (
            products["Total_Cost"]
            / (1 - target_fraction)
        )

        products["Target Revenue at Current Cost"] = (
            np.maximum(
                required_revenue,
                products["Revenue"],
            )
        )

    else:

        products["Target Revenue at Current Cost"] = (
            products["Revenue"].where(
                products["Total_Cost"].eq(0),
                np.nan,
            )
        )

    products["Required Revenue Increase"] = (
        products["Target Revenue at Current Cost"]
        - products["Revenue"]
    ).clip(lower=0)

    products["Required Revenue Increase (%)"] = (
        products["Required Revenue Increase"]
        / products["Revenue"].where(
            products["Revenue"].gt(0),
            np.nan,
        )
        * 100
    )

    products["Risk Level"] = np.select(
        [
            products["Gross_Profit"].lt(0),
            products["Margin Shortfall (pp)"].ge(20),
            products["Margin Poor Flag"],
        ],
        [
            "Critical",
            "High",
            "Moderate",
        ],
        default="Low",
    )

    products["Diagnostic Recommendation"] = (
        products.apply(
            diagnostic_recommendation,
            axis=1,
        )
    )

    return products.sort_values(
        [
            "Margin Shortfall (pp)",
            "Revenue",
            "Product ID",
        ],
        ascending=[False, False, True],
    ).reset_index(drop=True), metadata


def risk_summary(products):

    columns = [
        "Risk Level",
        "Products",
        "Revenue",
        "Gross_Profit",
        "Total_Cost",
        "Gross Margin (%)",
    ]

    if products.empty:
        return pd.DataFrame(columns=columns)

    result = (
        products.groupby(
            "Risk Level",
            observed=True,
        )
        .agg(
            Products=("Product ID", "nunique"),
            Revenue=("Revenue", "sum"),
            Gross_Profit=("Gross_Profit", "sum"),
            Total_Cost=("Total_Cost", "sum"),
        )
        .reset_index()
    )

    result["Gross Margin (%)"] = (
        result["Gross_Profit"]
        / result["Revenue"].replace(0, np.nan)
        * 100
    )

    return result


def diagnostic_summary(products, metadata):

    summary = {
        "total_products": int(len(products)),
        "thresholds": metadata,
        "cost_heavy_products": int(
            products["Cost Heavy Flag"].sum()
        ),
        "margin_poor_products": int(
            products["Margin Poor Flag"].sum()
        ),
        "repricing_review_candidates": int(
            products["Repricing Review Flag"].sum()
        ),
        "cost_negotiation_candidates": int(
            products["Cost Negotiation Flag"].sum()
        ),
        "portfolio_review_candidates": int(
            products["Portfolio Review Flag"].sum()
        ),
        "risk_distribution": {
            str(key): int(value)
            for key, value in products[
                "Risk Level"
            ].value_counts().items()
        },
    }

    if products.empty:
        return summary

    highest_cost = products.loc[
        products["Cost Ratio (%)"].idxmax()
    ]

    lowest_margin = products.loc[
        products["Gross Margin (%)"].idxmin()
    ]

    summary.update(
        {
            "highest_cost_ratio_product":
                str(highest_cost["Product Name"]),

            "highest_cost_ratio_percent":
                float(highest_cost["Cost Ratio (%)"]),

            "lowest_margin_product":
                str(lowest_margin["Product Name"]),

            "lowest_margin_percent":
                float(lowest_margin["Gross Margin (%)"]),

            "total_scenario_cost_reduction":
                float(
                    products["Required Cost Reduction"].sum()
                ),
        }
    )

    return summary
