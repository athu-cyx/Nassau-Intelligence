import numpy as np
import pandas as pd

from src.data.validation import (
    financial_validity,
    valid_units,
    validate_cleaned_data,
    validate_schema,
)


def clean_dataset(
    raw: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:

    validate_schema(raw)
    raw = raw.reset_index(drop=True)
    df = raw.copy()

    text_columns = [
        "Row ID",
        "Order ID",
        "Ship Mode",
        "Customer ID",
        "Country/Region",
        "City",
        "State/Province",
        "Postal Code",
        "Division",
        "Region",
        "Product ID",
        "Product Name",
    ]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    df["Product Name"] = (
        df["Product Name"]
        .str.replace(r"\s+", " ", regex=True)
        .str.replace(
            r"^Wonka Bar\s*-\s*",
            "Wonka Bar - ",
            regex=True,
        )
    )

    df["Division"] = (
        df["Division"]
        .str.strip()
        .str.title()
    )

    for column in ["Sales", "Cost", "Gross Profit", "Units"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        ).astype("float64")

    for column in ["Order Date", "Ship Date"]:
        df[column] = pd.to_datetime(
            df[column],
            format="%d-%m-%Y",
            errors="coerce",
        )

    duplicates = raw.duplicated(keep="first")

    duplicate_ids = (
        df.loc[~duplicates, "Row ID"]
        .duplicated(keep=False)
        .reindex(df.index, fill_value=False)
    )

    invalid_financial = ~financial_validity(df)
    invalid_order_dates = df["Order Date"].isna()
    invalid_unit_mask = ~valid_units(df["Units"])

    missing_identifiers = df[
        [
            "Row ID",
            "Order ID",
            "Product ID",
            "Product Name",
            "Division",
        ]
    ].isna().any(axis=1)

    reason_masks = {
        "Duplicate complete record": duplicates,
        "Conflicting duplicate Row ID": duplicate_ids,
        "Invalid financial record": invalid_financial,
        "Invalid order date": invalid_order_dates,
        "Missing essential identifier": missing_identifiers,
    }

    rejected_mask = pd.Series(False, index=df.index)

    for mask in reason_masks.values():
        rejected_mask |= mask

    rejected = raw.loc[rejected_mask].copy()

    rejected["Rejection Reason"] = [
        "; ".join(
            reason
            for reason, mask in reason_masks.items()
            if mask.loc[index]
        )
        for index in rejected.index
    ]

    # Unknown quantities are retained as missing.
    # No quantity is fabricated or replaced with zero.

    df.loc[invalid_unit_mask, "Units"] = np.nan
    df["Units"] = df["Units"].astype("Int64")

    clean = df.loc[~rejected_mask].copy()

    # Genuine negative profits are retained when reconciled.
    # Suspicious shipping dates are flagged, not rewritten.

    clean["Shipping Days"] = (
        clean["Ship Date"] - clean["Order Date"]
    ).dt.days.astype("Int64")

    clean["Shipping Date Flag"] = (
        clean["Ship Date"].isna()
        | clean["Shipping Days"].lt(0).fillna(False)
        | clean["Shipping Days"].gt(30).fillna(False)
    )

    clean["Units Missing Flag"] = clean["Units"].isna()

    clean["Gross Margin (%)"] = (
        clean["Gross Profit"] / clean["Sales"] * 100
    )

    clean["Profit per Unit"] = (
        clean["Gross Profit"]
        / clean["Units"].astype("Float64")
    )

    clean["Cost Ratio (%)"] = (
        clean["Cost"] / clean["Sales"] * 100
    )

    clean = clean.reset_index(drop=True)

    validate_cleaned_data(clean)

    sales = float(clean["Sales"].sum())
    cost = float(clean["Cost"].sum())
    profit = float(clean["Gross Profit"].sum())
    units = int(clean["Units"].sum())

    report = {
        "raw_records": int(len(raw)),
        "raw_columns": int(len(raw.columns)),
        "cleaned_records": int(len(clean)),
        "rejected_records": int(len(rejected)),
        "raw_missing_values": int(
            (raw.isna() | raw.eq("")).sum().sum()
        ),
        "duplicate_rows": int(duplicates.sum()),
        "conflicting_duplicate_row_ids": int(duplicate_ids.sum()),
        "invalid_financial_records": int(invalid_financial.sum()),
        "invalid_order_dates": int(invalid_order_dates.sum()),
        "missing_essential_identifiers": int(
            missing_identifiers.sum()
        ),
        "invalid_or_missing_units": int(invalid_unit_mask.sum()),
        "retained_records_with_missing_units": int(
            clean["Units Missing Flag"].sum()
        ),
        "shipping_date_flags": int(
            clean["Shipping Date Flag"].sum()
        ),
        "shipping_flag_rule": (
            "Missing ship date, negative shipping duration "
            "or duration greater than 30 days. "
            "Thirty days is an exploratory review threshold."
        ),
        "negative_profit_records_retained": int(
            clean["Gross Profit"].lt(0).sum()
        ),
        "unique_products": int(clean["Product ID"].nunique()),
        "distinct_order_ids": int(clean["Order ID"].nunique()),
        "unique_customers": int(clean["Customer ID"].nunique()),
        "unique_divisions": int(clean["Division"].nunique()),
        "unique_regions": int(clean["Region"].nunique()),
        "order_date_min": clean["Order Date"].min().strftime(
            "%Y-%m-%d"
        ),
        "order_date_max": clean["Order Date"].max().strftime(
            "%Y-%m-%d"
        ),
        "ship_date_min": (
            clean["Ship Date"].min().isoformat()
            if clean["Ship Date"].notna().any()
            else None
        ),
        "ship_date_max": (
            clean["Ship Date"].max().isoformat()
            if clean["Ship Date"].notna().any()
            else None
        ),
        "minimum_shipping_days": (
            int(clean["Shipping Days"].min())
            if clean["Shipping Days"].notna().any()
            else None
        ),
        "maximum_shipping_days": (
            int(clean["Shipping Days"].max())
            if clean["Shipping Days"].notna().any()
            else None
        ),
        "total_sales": round(sales, 2),
        "total_cost": round(cost, 2),
        "total_gross_profit": round(profit, 2),
        "total_units": units,
        "gross_margin_percent": round(
            profit / sales * 100, 6
        ) if sales else None,
        "financial_reconciliation_difference": round(
            sales - cost - profit, 8
        ),
    }

    return clean, rejected, report
