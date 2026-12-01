import numpy as np
import pandas as pd

from src.analytics.kpis import (
    division_kpis,
    product_kpis,
    calculate_kpis,
)


def analyze_divisions(df):

    divisions = division_kpis(df)

    portfolio = calculate_kpis(df)

    portfolio_margin = portfolio["gross_margin_percent"]

    if divisions.empty:

        for column in [
            "Average Transaction Margin (%)",
            "Median Transaction Margin (%)",
            "Average Product Margin (%)",
            "Product Count",
            "Margin Gap (pp)",
            "Contribution Gap (pp)",
            "Financial Efficiency Index",
            "Financial Status",
            "Structural Margin Risk Flag",
            "Recommended Action",
        ]:
            divisions[column] = pd.Series(dtype="object")

        return divisions

    transaction_margins = df.assign(
        Transaction_Margin=(
            df["Gross Profit"]
            / df["Sales"].replace(0, np.nan)
            * 100
        )
    )

    statistics = (
        transaction_margins.groupby(
            "Division",
            dropna=False,
            observed=True,
        )
        .agg(
            Average_Transaction_Margin=(
                "Transaction_Margin", "mean"
            ),
            Median_Transaction_Margin=(
                "Transaction_Margin", "median"
            ),
            Minimum_Transaction_Margin=(
                "Transaction_Margin", "min"
            ),
            Maximum_Transaction_Margin=(
                "Transaction_Margin", "max"
            ),
            Transaction_Margin_Std=(
                "Transaction_Margin",
                lambda values: values.std(ddof=0),
            ),
            Product_Count=("Product ID", "nunique"),
        )
        .reset_index()
    )

    statistics = statistics.rename(
        columns={
            "Average_Transaction_Margin":
                "Average Transaction Margin (%)",
            "Median_Transaction_Margin":
                "Median Transaction Margin (%)",
            "Minimum_Transaction_Margin":
                "Minimum Transaction Margin (%)",
            "Maximum_Transaction_Margin":
                "Maximum Transaction Margin (%)",
            "Transaction_Margin_Std":
                "Transaction Margin Spread (pp)",
            "Product_Count":
                "Product Count",
        }
    )

    divisions = divisions.merge(
        statistics,
        on="Division",
        how="left",
        validate="one_to_one",
    )

    products = product_kpis(df)

    average_product_margin = (
        products.groupby(
            "Division",
            dropna=False,
            observed=True,
        )["Gross Margin (%)"]
        .mean()
        .reset_index(
            name="Average Product Margin (%)"
        )
    )

    divisions = divisions.merge(
        average_product_margin,
        on="Division",
        how="left",
        validate="one_to_one",
    )

    divisions["Margin Gap (pp)"] = (
        divisions["Gross Margin (%)"] - portfolio_margin
    )

    divisions["Contribution Gap (pp)"] = (
        divisions["Profit Contribution (%)"]
        - divisions["Revenue Contribution (%)"]
    )

    divisions["Financial Efficiency Index"] = (
        divisions["Gross Margin (%)"] / portfolio_margin
        if portfolio_margin is not None
        and portfolio_margin > 0
        else np.nan
    )

    divisions["Financial Status"] = np.select(
        [
            divisions["Gross_Profit"].lt(0),
            divisions["Margin Gap (pp)"].gt(1e-8),
            divisions["Margin Gap (pp)"].lt(-1e-8),
        ],
        [
            "Loss Making",
            "Above Portfolio Margin",
            "Below Portfolio Margin",
        ],
        default="At Portfolio Margin",
    )

    # Exploratory screening flag.
    # Below-portfolio margin does not independently
    # establish a permanent structural business problem.

    divisions["Structural Margin Risk Flag"] = (
        divisions["Margin Gap (pp)"].lt(-1e-8)
        | divisions["Gross_Profit"].lt(0)
    )

    divisions["Financial Efficiency Rank"] = (
        divisions["Gross Margin (%)"]
        .rank(
            method="min",
            ascending=False,
        )
        .astype("Int64")
    )

    divisions["Recommended Action"] = (
        divisions.apply(
            division_recommendation,
            axis=1,
        )
    )

    return divisions.sort_values(
        ["Gross_Profit", "Division"],
        ascending=[False, True],
    ).reset_index(drop=True)


def division_recommendation(row):

    if row["Gross_Profit"] < 0:
        return (
            "Investigate gross losses, manufacturing "
            "costs and pricing policies."
        )

    if row["Structural Margin Risk Flag"]:
        return (
            "Review product mix, manufacturing costs "
            "and pricing for potential margin improvement."
        )

    return (
        "Protect current margins and assess sustainable "
        "opportunities for revenue growth."
    )


def division_margin_distribution(df):

    products = product_kpis(df)

    return products[
        [
            "Division",
            "Product ID",
            "Product Name",
            "Revenue",
            "Gross_Profit",
            "Gross Margin (%)",
            "Records",
        ]
    ].copy()


def division_monthly_performance(df):

    data = df.copy()

    data["Month"] = (
        data["Order Date"]
        .dt.to_period("M")
        .astype(str)
    )

    result = (
        data.groupby(
            ["Month", "Division"],
            observed=True,
            dropna=False,
        )
        .agg(
            Revenue=("Sales", "sum"),
            Gross_Profit=("Gross Profit", "sum"),
            Total_Cost=("Cost", "sum"),
            Units=("Units", "sum"),
            Records=("Row ID", "count"),
        )
        .reset_index()
    )

    result["Gross Margin (%)"] = (
        result["Gross_Profit"]
        / result["Revenue"].replace(0, np.nan)
        * 100
    )

    return result.sort_values(
        ["Month", "Division"]
    ).reset_index(drop=True)


def division_analysis_summary(df, divisions):

    if divisions.empty:
        return {
            "total_divisions": 0,
            "portfolio_margin_percent": None,
            "margin_review_divisions": [],
        }

    portfolio = calculate_kpis(df)

    highest_profit = divisions.loc[
        divisions["Gross_Profit"].idxmax()
    ]

    highest_margin = divisions.loc[
        divisions["Gross Margin (%)"].idxmax()
    ]

    lowest_margin = divisions.loc[
        divisions["Gross Margin (%)"].idxmin()
    ]

    return {
        "total_divisions": int(len(divisions)),
        "portfolio_margin_percent":
            portfolio["gross_margin_percent"],

        "highest_revenue_division": str(
            divisions.loc[
                divisions["Revenue"].idxmax(),
                "Division",
            ]
        ),

        "highest_profit_division":
            str(highest_profit["Division"]),

        "highest_profit_value":
            float(highest_profit["Gross_Profit"]),

        "highest_margin_division":
            str(highest_margin["Division"]),

        "highest_margin_percent":
            float(highest_margin["Gross Margin (%)"]),

        "lowest_margin_division":
            str(lowest_margin["Division"]),

        "lowest_margin_percent":
            float(lowest_margin["Gross Margin (%)"]),

        "margin_review_divisions": (
            divisions.loc[
                divisions["Structural Margin Risk Flag"],
                "Division",
            ].tolist()
        ),

        "largest_profit_contribution_percent": (
            float(
                divisions["Profit Contribution (%)"].max()
            )
            if divisions["Profit Contribution (%)"]
            .notna().any()
            else None
        ),
    }
