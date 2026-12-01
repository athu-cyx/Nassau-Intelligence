import math

import numpy as np
import pandas as pd

from src.analytics.kpis import (
    product_kpis,
    calculate_kpis,
)


def validate_threshold(threshold):

    threshold = float(threshold)

    if not math.isfinite(threshold):
        raise ValueError("Margin threshold must be finite.")

    if not 0 <= threshold <= 100:
        raise ValueError(
            "Margin threshold must be between 0 and 100."
        )

    return threshold


def profitability_thresholds(df, margin_threshold=None):

    products = product_kpis(df)

    overall = calculate_kpis(df)

    portfolio_margin = overall["gross_margin_percent"]

    if margin_threshold is not None:
        margin_threshold = validate_threshold(
            margin_threshold
        )

    return {
        "revenue_threshold": (
            float(products["Revenue"].median())
            if not products.empty
            else None
        ),
        "profit_threshold": (
            float(products["Gross_Profit"].median())
            if not products.empty
            else None
        ),
        "margin_threshold": (
            margin_threshold
            if margin_threshold is not None
            else portfolio_margin
        ),
        "portfolio_margin": portfolio_margin,
        "margin_threshold_source": (
            "User-defined"
            if margin_threshold is not None
            else "Selected portfolio weighted margin"
        ),
    }


def classify_product(row, thresholds):

    high_sales = (
        row["Revenue"] >= thresholds["revenue_threshold"]
    )

    high_margin = (
        row["Gross Margin (%)"]
        >= thresholds["margin_threshold"]
    )

    if high_sales and high_margin:
        return "Star Product"

    if high_sales and not high_margin:
        return "Margin Risk"

    if not high_sales and high_margin:
        return "Growth Potential"

    return "Underperformer"


def recommend_action(row):

    if row["Gross_Profit"] < 0:

        return (
            "Investigate losses and review "
            "pricing and manufacturing costs."
        )

    category = row["Performance Category"]

    recommendations = {
        "Star Product": (
            "Protect profitability and maintain "
            "product availability."
        ),
        "Margin Risk": (
            "Review selling prices, discounts "
            "and manufacturing costs."
        ),
        "Growth Potential": (
            "Evaluate demand and opportunities "
            "for controlled sales expansion."
        ),
        "Underperformer": (
            "Review demand, pricing and portfolio "
            "viability before discontinuation decisions."
        ),
    }

    return recommendations[category]


def analyze_products(df, margin_threshold=None):

    products = product_kpis(df)

    thresholds = profitability_thresholds(
        df,
        margin_threshold,
    )

    if products.empty:

        extra_columns = [
            "Performance Category",
            "High Sales",
            "High Profit",
            "High Margin",
            "High Profit High Margin",
            "High Sales Low Margin",
            "Low Sales Low Profit",
            "Margin Risk Flag",
            "Small Sample Flag",
            "Recommended Action",
        ]

        for column in extra_columns:
            products[column] = pd.Series(dtype="object")

        return products, thresholds

    products["High Sales"] = (
        products["Revenue"]
        .ge(thresholds["revenue_threshold"])
    )

    products["High Profit"] = (
        products["Gross_Profit"]
        .ge(thresholds["profit_threshold"])
    )

    products["High Margin"] = (
        products["Gross Margin (%)"]
        .ge(thresholds["margin_threshold"])
    )

    products["High Profit High Margin"] = (
        products["High Profit"]
        & products["High Margin"]
    )

    products["High Sales Low Margin"] = (
        products["High Sales"]
        & ~products["High Margin"]
    )

    products["Low Sales Low Profit"] = (
        ~products["High Sales"]
        & ~products["High Profit"]
    )

    products["Margin Risk Flag"] = (
        ~products["High Margin"]
    )

    # Exploratory sample-size flag.
    # This is not a statistical significance test.

    products["Small Sample Flag"] = (
        products["Records"].lt(10)
    )

    products["Performance Category"] = products.apply(
        classify_product,
        axis=1,
        thresholds=thresholds,
    )

    products["Recommended Action"] = products.apply(
        recommend_action,
        axis=1,
    )

    small_samples = products["Small Sample Flag"]

    products.loc[
        small_samples,
        "Recommended Action",
    ] += " Limited observations; validate demand first."

    products = products.sort_values(
        ["Gross_Profit", "Revenue", "Product ID"],
        ascending=[False, False, True],
    ).reset_index(drop=True)

    return products, thresholds


def product_leaderboard(df, metric="Gross_Profit"):

    allowed = [
        "Gross_Profit",
        "Gross Margin (%)",
        "Revenue",
        "Profit per Unit",
        "Profit Contribution (%)",
    ]

    if metric not in allowed:
        raise ValueError(
            f"Unsupported ranking metric: {metric}"
        )

    products = product_kpis(df)

    result = products.sort_values(
        [metric, "Product ID"],
        ascending=[False, True],
        na_position="last",
    ).reset_index(drop=True)

    result["Leaderboard Rank"] = (
        result[metric]
        .rank(method="min", ascending=False)
        .astype("Int64")
    )

    return result


def performance_category_summary(products):

    columns = [
        "Performance Category",
        "Products",
        "Revenue",
        "Gross_Profit",
        "Gross Margin (%)",
    ]

    if products.empty:
        return pd.DataFrame(columns=columns)

    summary = (
        products.groupby(
            "Performance Category",
            observed=True,
        )
        .agg(
            Products=("Product ID", "nunique"),
            Revenue=("Revenue", "sum"),
            Gross_Profit=("Gross_Profit", "sum"),
        )
        .reset_index()
    )

    summary["Gross Margin (%)"] = (
        summary["Gross_Profit"]
        / summary["Revenue"].replace(0, np.nan)
        * 100
    )

    return summary.sort_values(
        "Gross_Profit",
        ascending=False,
    ).reset_index(drop=True)


def search_products(products, query=""):

    query = str(query).strip()

    if not query:
        return products.copy()

    matches = (
        products["Product Name"]
        .str.contains(
            query,
            case=False,
            regex=False,
            na=False,
        )
        |
        products["Product ID"]
        .str.contains(
            query,
            case=False,
            regex=False,
            na=False,
        )
    )

    return products.loc[matches].copy()


def product_analysis_summary(products, thresholds):

    if products.empty:

        return {
            "total_products": 0,
            "thresholds": thresholds,
            "categories": {},
            "high_profit_high_margin_products": 0,
            "high_sales_low_margin_products": 0,
            "low_sales_low_profit_products": 0,
            "margin_risk_products": 0,
            "small_sample_products": 0,
        }

    return {
        "total_products": int(len(products)),
        "thresholds": thresholds,

        "categories": {
            str(key): int(value)
            for key, value in products[
                "Performance Category"
            ].value_counts().items()
        },

        "highest_profit_product": str(
            products.loc[
                products["Gross_Profit"].idxmax(),
                "Product Name",
            ]
        ),

        "highest_margin_product": str(
            products.loc[
                products["Gross Margin (%)"].idxmax(),
                "Product Name",
            ]
        ),

        "lowest_margin_product": str(
            products.loc[
                products["Gross Margin (%)"].idxmin(),
                "Product Name",
            ]
        ),

        "high_profit_high_margin_products": int(
            products["High Profit High Margin"].sum()
        ),

        "high_sales_low_margin_products": int(
            products["High Sales Low Margin"].sum()
        ),

        "low_sales_low_profit_products": int(
            products["Low Sales Low Profit"].sum()
        ),

        "margin_risk_products": int(
            products["Margin Risk Flag"].sum()
        ),

        "small_sample_products": int(
            products["Small Sample Flag"].sum()
        ),
    }
