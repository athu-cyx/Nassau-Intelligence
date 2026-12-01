import numpy as np
import pandas as pd


def period_performance(df, group_columns=None, frequency="M"):

    if frequency not in {"M", "Y"}:
        raise ValueError("Frequency must be M or Y.")

    group_columns = list(group_columns or [])

    data = df.copy()

    data["Period"] = (
        data["Order Date"]
        .dt.to_period(frequency)
        .astype(str)
    )

    data["Period Index"] = (
        data["Order Date"].dt.year * 12
        + data["Order Date"].dt.month
        if frequency == "M"
        else data["Order Date"].dt.year
    )

    grouping = group_columns + [
        "Period",
        "Period Index",
    ]

    result = (
        data.groupby(
            grouping,
            observed=True,
            dropna=False,
        )
        .agg(
            Revenue=("Sales", "sum"),
            Total_Cost=("Cost", "sum"),
            Gross_Profit=("Gross Profit", "sum"),
            Units=("Units", "sum"),
            Records=("Row ID", "count"),
        )
        .reset_index()
    )

    result["Gross Margin (%)"] = (
        result["Gross_Profit"]
        / result["Revenue"].where(
            result["Revenue"].gt(0),
            np.nan,
        )
        * 100
    )

    result = result.sort_values(
        group_columns + ["Period Index"]
    ).reset_index(drop=True)

    if group_columns:

        groups = result.groupby(
            group_columns,
            observed=True,
            dropna=False,
        )

        previous_index = groups["Period Index"].shift()

        previous_margin = groups["Gross Margin (%)"].shift()

        previous_revenue = groups["Revenue"].shift()

        previous_profit = groups["Gross_Profit"].shift()

    else:

        previous_index = result["Period Index"].shift()

        previous_margin = result["Gross Margin (%)"].shift()

        previous_revenue = result["Revenue"].shift()

        previous_profit = result["Gross_Profit"].shift()

    consecutive = (
        result["Period Index"] - previous_index
    ).eq(1)

    result["Margin Change (pp)"] = (
        result["Gross Margin (%)"] - previous_margin
    ).where(consecutive)

    result["Revenue Growth (%)"] = (
        (result["Revenue"] - previous_revenue)
        / previous_revenue.where(
            previous_revenue.gt(0),
            np.nan,
        )
        * 100
    ).where(consecutive)

    result["Gross Profit Growth (%)"] = (
        (result["Gross_Profit"] - previous_profit)
        / previous_profit.where(
            previous_profit.gt(0),
            np.nan,
        )
        * 100
    ).where(consecutive)

    return result


def monthly_performance(df):

    return period_performance(df)


def yearly_performance(df):

    return period_performance(
        df,
        frequency="Y",
    )


def product_monthly_performance(df):

    return period_performance(
        df,
        ["Product ID", "Product Name", "Division"],
    )


def division_monthly_performance(df):

    return period_performance(
        df,
        ["Division"],
    )


def summarize_margin_history(monthly):

    valid = monthly.dropna(
        subset=["Gross Margin (%)"]
    ).sort_values("Period Index")

    if valid.empty:

        return {
            "Observed Months": 0,
            "Month Coverage (%)": None,
            "Total Revenue": 0.0,
            "Total Gross Profit": 0.0,
            "Weighted Margin (%)": None,
            "Average Monthly Margin (%)": None,
            "Minimum Margin (%)": None,
            "Maximum Margin (%)": None,
            "Margin Range (pp)": None,
            "Margin Volatility (pp)": None,
            "Highest Margin Month": None,
            "Lowest Margin Month": None,
            "First Observed Margin (%)": None,
            "Last Observed Margin (%)": None,
            "First to Last Change (pp)": None,
            "Largest Monthly Decline (pp)": None,
            "Evidence Status": "Insufficient observations",
            "Stability Status": "Unavailable",
        }

    margins = valid["Gross Margin (%)"]

    count = len(valid)

    calendar_months = int(
        valid["Period Index"].max()
        - valid["Period Index"].min()
        + 1
    )

    revenue = float(valid["Revenue"].sum())
    profit = float(valid["Gross_Profit"].sum())

    volatility = (
        float(margins.std(ddof=0))
        if count >= 2
        else None
    )

    decline_values = valid["Margin Change (pp)"].dropna()

    largest_decline = (
        float(min(0.0, decline_values.min()))
        if not decline_values.empty
        else None
    )

    if count < 2:
        status = "Unavailable"

    elif volatility <= 1e-8:
        status = "Constant observed margin"

    elif volatility <= 1:
        status = "Low observed volatility"

    elif volatility <= 5:
        status = "Moderate observed volatility"

    else:
        status = "High observed volatility"

    return {
        "Observed Months": int(count),

        "Month Coverage (%)": (
            count / calendar_months * 100
        ),

        "Total Revenue": revenue,

        "Total Gross Profit": profit,

        "Weighted Margin (%)": (
            profit / revenue * 100
        ),

        "Average Monthly Margin (%)": (
            float(margins.mean())
        ),

        "Minimum Margin (%)": (
            float(margins.min())
        ),

        "Maximum Margin (%)": (
            float(margins.max())
        ),

        "Margin Range (pp)": (
            float(margins.max() - margins.min())
        ),

        "Margin Volatility (pp)": volatility,

        "Highest Margin Month": str(
            valid.loc[margins.idxmax(), "Period"]
        ),

        "Lowest Margin Month": str(
            valid.loc[margins.idxmin(), "Period"]
        ),

        "First Observed Margin (%)": float(
            margins.iloc[0]
        ),

        "Last Observed Margin (%)": float(
            margins.iloc[-1]
        ),

        "First to Last Change (pp)": (
            float(margins.iloc[-1] - margins.iloc[0])
            if count >= 2
            else None
        ),

        "Largest Monthly Decline (pp)": largest_decline,

        "Evidence Status": (
            "Insufficient observations"
            if count < 2
            else "Limited observations"
            if count < 6
            else "Six or more observed months"
        ),

        "Stability Status": status,
    }


def grouped_volatility(monthly, group_columns):

    group_columns = list(group_columns)

    rows = []

    for key, group in monthly.groupby(
        group_columns,
        observed=True,
        dropna=False,
    ):

        if not isinstance(key, tuple):
            key = (key,)

        row = dict(zip(group_columns, key))

        row.update(
            summarize_margin_history(group)
        )

        rows.append(row)

    if not rows:

        columns = (
            group_columns
            + list(
                summarize_margin_history(monthly).keys()
            )
        )

        return pd.DataFrame(columns=columns)

    return pd.DataFrame(rows).sort_values(
        "Margin Volatility (pp)",
        ascending=False,
        na_position="last",
    ).reset_index(drop=True)


def analyze_volatility(df):

    monthly = monthly_performance(df)

    yearly = yearly_performance(df)

    product_monthly = product_monthly_performance(df)

    division_monthly = division_monthly_performance(df)

    product_volatility = grouped_volatility(
        product_monthly,
        ["Product ID", "Product Name", "Division"],
    )

    division_volatility = grouped_volatility(
        division_monthly,
        ["Division"],
    )

    summary = summarize_margin_history(monthly)

    summary["Products Analyzed"] = int(
        len(product_volatility)
    )

    summary["Divisions Analyzed"] = int(
        len(division_volatility)
    )

    summary["Products With Insufficient Observations"] = int(
        product_volatility["Observed Months"].lt(2).sum()
    )

    summary["Products With Constant Observed Margins"] = int(
        product_volatility["Stability Status"]
        .eq("Constant observed margin").sum()
    )

    return {
        "monthly_performance": monthly,
        "yearly_performance": yearly,
        "product_monthly_performance": product_monthly,
        "division_monthly_performance": division_monthly,
        "product_volatility": product_volatility,
        "division_volatility": division_volatility,
    }, summary
