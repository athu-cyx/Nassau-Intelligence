import json
import hashlib
from datetime import datetime, timezone

import pandas as pd

from src.data.loader import (
    ROOT,
    RAW_DATA,
    PROCESSED_DATA,
    REJECTED_DATA,
    REPORT_PATH,
    load_raw_data,
)

from src.data.cleaning import clean_dataset
from src.data.validation import validate_cleaned_data


def main() -> None:

    raw = load_raw_data()

    clean, rejected, report = clean_dataset(raw)

    reference = pd.read_csv(
        ROOT / "data/reference/product_factory_mapping.csv",
        encoding="utf-8-sig",
        dtype="string",
    )

    factories = pd.read_csv(
        ROOT / "data/reference/factories.csv",
        encoding="utf-8-sig",
    )

    if reference["Product ID"].duplicated().any():
        raise ValueError("Duplicate product factory mappings.")

    if factories["Factory"].duplicated().any():
        raise ValueError("Duplicate factory names.")

    if not reference["Factory"].isin(factories["Factory"]).all():
        raise ValueError("Unknown factory in reference mapping.")

    clean = clean.merge(
        reference[
            ["Product ID", "Reference Division", "Factory"]
        ],
        on="Product ID",
        how="left",
        validate="many_to_one",
    )

    clean["Division Mapping Mismatch"] = (
        clean["Reference Division"].notna()
        & clean["Division"].ne(clean["Reference Division"])
    ).fillna(False)

    # Preserve original dataset division classifications.

    unmapped = clean["Factory"].isna()

    report["unmapped_product_count"] = int(
        clean.loc[unmapped, "Product ID"].nunique()
    )

    report["unmapped_records"] = int(unmapped.sum())

    report["mapped_factories"] = int(clean["Factory"].nunique())

    report["division_mapping_mismatch_records"] = int(
        clean["Division Mapping Mismatch"].sum()
    )

    report["division_mapping_mismatch_products"] = (
        clean.loc[
            clean["Division Mapping Mismatch"],
            "Product Name"
        ]
        .drop_duplicates()
        .tolist()
    )

    report["source_sha256"] = hashlib.sha256(
        RAW_DATA.read_bytes()
    ).hexdigest()

    report["generated_at_utc"] = datetime.now(
        timezone.utc
    ).isoformat()

    validate_cleaned_data(clean)

    if len(raw) != len(clean) + len(rejected):
        raise ValueError("Record count reconciliation failed.")

    PROCESSED_DATA.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    clean.to_csv(
        PROCESSED_DATA,
        index=False,
        date_format="%Y-%m-%d",
        encoding="utf-8",
    )

    rejected.to_csv(
        REJECTED_DATA,
        index=False,
        encoding="utf-8",
    )

    REPORT_PATH.write_text(
        json.dumps(report, indent=4, allow_nan=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 58)
    print(" NASSAU INTELLIGENCE - DATA QUALITY REPORT")
    print("=" * 58)

    for key, value in report.items():

        if key == "source_sha256":
            continue

        label = key.replace("_", " ").title()

        print(f"{label:<40}: {value}")

    print("=" * 58)

    print("\n[PASS] Data cleaning completed")
    print("[PASS] Financial validation completed")
    print("[PASS] Factory mapping validated")
    print("[PASS] Record count reconciliation completed")

    print(f"\nCleaned data: {PROCESSED_DATA}")
    print(f"Rejected records: {REJECTED_DATA}")
    print(f"Quality report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
