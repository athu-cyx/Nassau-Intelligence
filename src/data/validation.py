import numpy as np
import pandas as pd

from src.data.loader import REQUIRED_COLUMNS


FINANCIAL_TOLERANCE = 0.005


def validate_schema(df: pd.DataFrame) -> None:

    if not df.columns.is_unique:
        raise ValueError("Duplicate column names.")
    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Empty dataset.")


def financial_validity(df: pd.DataFrame) -> pd.Series:

    values = df[["Sales", "Cost", "Gross Profit"]]

    finite = pd.Series(
        np.isfinite(values.to_numpy(dtype=float)).all(axis=1),
        index=df.index,
    )

    reconciled = (
        df["Sales"] - df["Cost"] - df["Gross Profit"]
    ).abs().le(FINANCIAL_TOLERANCE)

    return (
        values.notna().all(axis=1)
        & finite
        & df["Sales"].gt(0)
        & df["Cost"].ge(0)
        & reconciled
    ).fillna(False)


def valid_units(units: pd.Series) -> pd.Series:

    numeric = pd.to_numeric(units, errors="coerce")

    finite = pd.Series(
        np.isfinite(numeric.to_numpy(dtype=float)),
        index=units.index,
    )

    return (
        numeric.notna()
        & finite
        & numeric.gt(0)
        & numeric.mod(1).eq(0)
    ).fillna(False)


def validate_cleaned_data(df: pd.DataFrame) -> None:

    validate_schema(df)

    if df["Row ID"].isna().any():
        raise ValueError("Missing Row IDs remain.")

    row_ids = df["Row ID"].astype("string").str.strip()
    if row_ids.eq("").any():
        raise ValueError("Blank Row ID.")
    if row_ids.duplicated().any():
        raise ValueError("Duplicate Row IDs remain.")

    dates = df["Order Date"]
    if not pd.api.types.is_datetime64_any_dtype(dates):
        raise ValueError("Processed Order Date must be a datetime column.")
    if dates.isna().any():
        raise ValueError("Invalid order dates remain.")

    if not financial_validity(df).all():
        raise ValueError("Invalid financial records remain.")

    known_units = df["Units"].dropna()

    if not valid_units(known_units).all():
        raise ValueError("Invalid non-missing unit values remain.")

    for column in [
        "Order ID",
        "Product ID",
        "Product Name",
        "Division",
    ]:
        if df[column].astype("string").str.strip().fillna("").eq("").any():
            raise ValueError(f"Missing required values: {column}")

    for column in [
        "Product Name",
        "Division",
    ]:
        conflicts = (
            df.groupby("Product ID")[column]
            .nunique()
            .gt(1)
        )

        if conflicts.any():
            raise ValueError(
                f"Conflicting {column} values for the same Product ID."
            )
