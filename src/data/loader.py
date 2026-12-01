from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

RAW_DATA = ROOT / "data" / "raw" / "Nassau Candy Distributor.csv"
PROCESSED_DATA = ROOT / "data" / "processed" / "cleaned_orders.csv"
REJECTED_DATA = ROOT / "data" / "processed" / "rejected_orders.csv"
REPORT_PATH = ROOT / "reports" / "testing" / "data_quality.json"

REQUIRED_COLUMNS = [
    "Row ID",
    "Order ID",
    "Order Date",
    "Ship Date",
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
    "Sales",
    "Units",
    "Gross Profit",
    "Cost",
]


def load_raw_data() -> pd.DataFrame:

    if not RAW_DATA.is_file():
        raise FileNotFoundError(f"Dataset not found: {RAW_DATA}")

    df = pd.read_csv(
        RAW_DATA,
        encoding="utf-8-sig",
        dtype="string",
        keep_default_na=False,
    )

    df.columns = df.columns.str.strip()

    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if df.empty:
        raise ValueError("Dataset contains no records.")

    return df[REQUIRED_COLUMNS].copy()


def load_processed_data() -> pd.DataFrame:

    if not PROCESSED_DATA.is_file():
        raise FileNotFoundError(
            "Processed dataset not found. Run data preparation first."
        )

    df = pd.read_csv(
        PROCESSED_DATA,
        dtype={
            "Row ID": "string",
            "Order ID": "string",
            "Customer ID": "string",
            "Product ID": "string",
            "Postal Code": "string",
            "Units": "Int64",
        },
    )

    for column in ["Order Date", "Ship Date"]:
        df[column] = pd.to_datetime(
            df[column],
            format="%Y-%m-%d",
            errors="coerce",
        )

    return df
