import math

import numpy as np
import pandas as pd

from src.analytics.eda import group_summary, monthly_summary


def safe_divide(numerator, denominator, multiplier=1.0):

    if pd.isna(numerator) or pd.isna(denominator):
        return None

    numerator = float(numerator)
    denominator = float(denominator)

    if not math.isfinite(numerator):
        return None

    if not math.isfinite(denominator):
        return None

    if denominator <= 0:
        return None

    return numerator / denominator * multiplier


def calculate_margin_volatility(df):

    if df.empty:
        return None

    monthly = monthly_summary(df)

    margins = monthly["Gross Margin (%)"].dropna()

    if len(margins) < 2:
        return None

    return float(margins.std(ddof=0))


def calculate_kpis(df):

    revenue = float(df["Sales"].sum())
    cost = float(df["Cost"].sum())
    profit = float(df["Gross Profit"].sum())

    units_known = int(df["Units"].sum())

    missing_units = int(df["Units"].isna().sum())

    complete_unit_data = (
        not df.empty
        and missing_units == 0
        and units_known > 0
    )

    orders = int(df["Order ID"].nunique())

    return {
        "total_revenue": revenue,
        "total_cost": cost,
        "gross_profit": profit,

        "gross_margin_percent": safe_divide(
            profit, revenue, 100
        ),

        "cost_ratio_percent": safe_divide(
            cost, revenue, 100
        ),

        "total_units": (
            units_known
            if complete_unit_data
            else None
        ),

        "known_units": units_known,

        "profit_per_unit": (
            safe_divide(profit, units_known)
            if complete_unit_data
            else None
        ),

        "revenue_per_unit": (
            safe_divide(revenue, units_known)
            if complete_unit_data
            else None
        ),

        "cost_per_unit": (
            safe_divide(cost, units_known)
            if complete_unit_data
            else None
        ),

        "distinct_order_ids": orders,

        "revenue_per_distinct_order_id": safe_divide(
            revenue, orders
        ),

        "profit_per_distinct_order_id": safe_divide(
            profit, orders
        ),

        "records": int(len(df)),

        "products": int(
            df["Product ID"].nunique()
        ),

        "customers": int(
            df["Customer ID"].nunique()
        ),

        "divisions": int(
            df["Division"].nunique()
        ),

        "regions": int(
            df["Region"].nunique()
        ),

        "factories": int(
            df["Factory"].nunique()
        ),

        "missing_unit_records": missing_units,

        "unit_data_coverage_percent": safe_divide(
            len(df) - missing_units,
            len(df),
            100,
        ),

        "margin_volatility_pp":
            calculate_margin_volatility(df),

        "negative_profit_records": int(
            df["Gross Profit"].lt(0).sum()
        ),

        "financial_reconciliation_difference": (
            revenue - cost - profit
        ),
    }


def calculate_group_kpis(df, group_columns):

    if isinstance(group_columns, str):
        group_columns = [group_columns]

    if not group_columns:
        raise ValueError("At least one grouping column is required.")

    missing = set(group_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"Invalid grouping columns: {sorted(missing)}"
        )

    summary = group_summary(
        df,
        group_columns,
    )

    coverage = (
        df.groupby(
            group_columns,
            dropna=False,
            observed=True,
        )
        .agg(
            Known_Unit_Records=("Units", "count"),
        )
        .reset_index()
    )

    summary = summary.merge(
        coverage,
        on=group_columns,
        how="left",
        validate="one_to_one",
    )

    summary["Missing Unit Records"] = (
        summary["Records"]
        - summary["Known_Unit_Records"]
    )

    summary["Unit Data Coverage (%)"] = (
        summary["Known_Unit_Records"]
        / summary["Records"].replace(0, np.nan)
        * 100
    )

    complete_units = (
        summary["Missing Unit Records"].eq(0)
        & summary["Units"].gt(0)
    )

    denominator = summary["Units"].where(
        complete_units,
        np.nan,
    )

    summary["Profit per Unit"] = (
        summary["Gross_Profit"] / denominator
    )

    summary["Revenue per Unit"] = (
        summary["Revenue"] / denominator
    )

    summary["Cost per Unit"] = (
        summary["Total_Cost"] / denominator
    )

    summary["Cost Ratio (%)"] = (
        summary["Total_Cost"]
        / summary["Revenue"].where(
            summary["Revenue"].gt(0),
            np.nan,
        )
        * 100
    )

    total_profit = float(df["Gross Profit"].sum())

    # Profit contribution is undefined when total profit
    # is zero or negative. Valid losses remain in the data.

    if total_profit <= 0:
        summary["Profit Contribution (%)"] = np.nan

    summary["Profit Rank"] = (
        summary["Gross_Profit"]
        .rank(method="min", ascending=False)
        .astype("Int64")
    )

    summary["Margin Rank"] = (
        summary["Gross Margin (%)"]
        .rank(method="min", ascending=False)
        .astype("Int64")
    )

    summary["Revenue Rank"] = (
        summary["Revenue"]
        .rank(method="min", ascending=False)
        .astype("Int64")
    )

    return summary


def product_kpis(df):

    return calculate_group_kpis(
        df,
        ["Product ID", "Product Name", "Division"],
    )


def division_kpis(df):

    return calculate_group_kpis(
        df,
        ["Division"],
    )


def factory_kpis(df):

    return calculate_group_kpis(
        df,
        ["Factory"],
    )


def region_kpis(df):

    return calculate_group_kpis(
        df,
        ["Region"],
    )


def build_kpi_tables(df):

    return {
        "product_kpis": product_kpis(df),
        "division_kpis": division_kpis(df),
        "factory_kpis": factory_kpis(df),
        "region_kpis": region_kpis(df),
    }
