import numpy as np
import pandas as pd


FINANCIAL_COLUMNS = [
    "Sales",
    "Cost",
    "Gross Profit",
    "Units",
]


def safe_ratio(numerator, denominator, multiplier=1):

    return (
        numerator
        .div(denominator.replace(0, np.nan))
        .mul(multiplier)
    )


def descriptive_statistics(df):

    columns = FINANCIAL_COLUMNS + [
        "Gross Margin (%)",
        "Profit per Unit",
        "Cost Ratio (%)",
    ]

    result = df[columns].describe().T

    result["missing"] = df[columns].isna().sum()
    result["median"] = df[columns].median()
    result["skewness"] = df[columns].skew()
    result["variance"] = df[columns].var()

    return result.reset_index(
        names="Metric"
    )


def group_summary(df, group_columns):

    summary = (
        df.groupby(
            group_columns,
            dropna=False,
            observed=True,
        )
        .agg(
            Records=("Row ID", "count"),
            Orders=("Order ID", "nunique"),
            Revenue=("Sales", "sum"),
            Total_Cost=("Cost", "sum"),
            Gross_Profit=("Gross Profit", "sum"),
            Units=("Units", "sum"),
        )
        .reset_index()
    )

    summary["Gross Margin (%)"] = safe_ratio(
        summary["Gross_Profit"],
        summary["Revenue"],
        100,
    )

    total_sales = df["Sales"].sum()
    total_profit = df["Gross Profit"].sum()

    summary["Revenue Contribution (%)"] = (
        summary["Revenue"] / total_sales * 100
        if total_sales
        else np.nan
    )

    summary["Profit Contribution (%)"] = (
        summary["Gross_Profit"] / total_profit * 100
        if total_profit
        else np.nan
    )

    return summary.sort_values(
        "Revenue",
        ascending=False,
    ).reset_index(drop=True)


def monthly_summary(df):

    data = df.copy()

    data["Month"] = (
        data["Order Date"]
        .dt.to_period("M")
        .astype(str)
    )

    summary = group_summary(data, ["Month"])

    return summary.sort_values(
        "Month"
    ).reset_index(drop=True)


def yearly_summary(df):

    data = df.copy()

    data["Year"] = data["Order Date"].dt.year

    return group_summary(
        data,
        ["Year"],
    ).sort_values("Year").reset_index(drop=True)


def product_summary(df):

    return group_summary(
        df,
        [
            "Product ID",
            "Product Name",
            "Division",
        ],
    )


def division_summary(df):

    return group_summary(
        df,
        ["Division"],
    )


def regional_summary(df):

    return group_summary(
        df,
        ["Region"],
    )


def state_summary(df):

    return group_summary(
        df,
        [
            "Country/Region",
            "State/Province",
        ],
    )


def factory_summary(df):

    return group_summary(
        df,
        ["Factory"],
    )


def correlation_matrix(df):

    columns = FINANCIAL_COLUMNS + [
        "Gross Margin (%)",
        "Profit per Unit",
        "Cost Ratio (%)",
    ]

    return df[columns].corr(
        method="pearson"
    )


def outlier_summary(df):

    results = []

    for column in FINANCIAL_COLUMNS:

        values = df[column].dropna()

        if values.empty:
            continue

        q1 = float(values.quantile(0.25))
        q3 = float(values.quantile(0.75))

        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        flagged = (
            values.lt(lower)
            | values.gt(upper)
        )

        results.append(
            {
                "Metric": column,
                "Q1": q1,
                "Q3": q3,
                "IQR": iqr,
                "Lower Bound": lower,
                "Upper Bound": upper,
                "Potential Outliers": int(flagged.sum()),
                "Outlier Percentage": float(
                    flagged.mean() * 100
                ),
            }
        )

    return pd.DataFrame(results)


def dataset_profile(df):

    monthly = monthly_summary(df)

    products = product_summary(df)

    return {
        "records": int(len(df)),
        "products": int(df["Product ID"].nunique()),
        "divisions": int(df["Division"].nunique()),
        "regions": int(df["Region"].nunique()),
        "factories": int(df["Factory"].nunique()),
        "customers": int(df["Customer ID"].nunique()),
        "distinct_order_ids": int(df["Order ID"].nunique()),
        "countries": int(df["Country/Region"].nunique()),
        "order_date_start": (
            df["Order Date"].min().strftime("%Y-%m-%d")
        ),
        "order_date_end": (
            df["Order Date"].max().strftime("%Y-%m-%d")
        ),
        "months_observed": int(len(monthly)),
        "total_revenue": round(
            float(df["Sales"].sum()), 2
        ),
        "total_cost": round(
            float(df["Cost"].sum()), 2
        ),
        "total_gross_profit": round(
            float(df["Gross Profit"].sum()), 2
        ),
        "total_known_units": int(df["Units"].sum()),
        "overall_gross_margin_percent": round(
            float(
                df["Gross Profit"].sum()
                / df["Sales"].sum()
                * 100
            ),
            6,
        ),
        "minimum_monthly_margin_percent": round(
            float(monthly["Gross Margin (%)"].min()),
            6,
        ),
        "maximum_monthly_margin_percent": round(
            float(monthly["Gross Margin (%)"].max()),
            6,
        ),
        "monthly_margin_std_dev_pp": (
            round(
                float(
                    monthly["Gross Margin (%)"].std(ddof=0)
                ),
                6,
            )
        ),
        "highest_revenue_product": str(
            products.iloc[0]["Product Name"]
        ),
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
        "shipping_anomaly_records": int(
            df["Shipping Date Flag"].sum()
        ),
    }


def build_eda_tables(df):

    return {
        "descriptive_statistics":
            descriptive_statistics(df),

        "product_summary":
            product_summary(df),

        "division_summary":
            division_summary(df),

        "regional_summary":
            regional_summary(df),

        "state_summary":
            state_summary(df),

        "factory_summary":
            factory_summary(df),

        "monthly_summary":
            monthly_summary(df),

        "yearly_summary":
            yearly_summary(df),

        "correlation_matrix":
            correlation_matrix(df).reset_index(
                names="Metric"
            ),

        "outlier_summary":
            outlier_summary(df),

        "missing_values":
            pd.DataFrame(
                {
                    "Column": df.columns,
                    "Missing Values": (
                        df.isna().sum().values
                    ),
                    "Missing Percentage": (
                        df.isna().mean().values * 100
                    ),
                }
            ),
    }
