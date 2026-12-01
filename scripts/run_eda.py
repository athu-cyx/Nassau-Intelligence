import json
from datetime import datetime, timezone

from src.data.loader import (
    ROOT,
    load_processed_data,
)

from src.data.validation import (
    validate_cleaned_data,
)

from src.analytics.eda import (
    dataset_profile,
    build_eda_tables,
)

from src.visualization.eda_charts import (
    build_eda_charts,
)


EDA_ROOT = ROOT / "reports" / "eda"
TABLES_DIR = EDA_ROOT / "tables"
CHARTS_DIR = EDA_ROOT / "charts"


def main():

    TABLES_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    CHARTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    df = load_processed_data()

    validate_cleaned_data(df)

    print("\n[PASS] Cleaned dataset loaded")
    print(f"[INFO] Records: {len(df):,}")

    print("\nGenerating statistical tables...")

    tables = build_eda_tables(df)

    for name, table in tables.items():

        destination = TABLES_DIR / f"{name}.csv"

        table.to_csv(
            destination,
            index=False,
            encoding="utf-8",
        )

        print(
            f"[PASS] {name}: "
            f"{len(table):,} rows"
        )

    print("\nGenerating interactive charts...")

    charts = build_eda_charts(df)

    for name, chart in charts.items():

        destination = CHARTS_DIR / f"{name}.html"

        chart.write_html(
            destination,
            include_plotlyjs=True,
            full_html=True,
            config={
                "responsive": True,
                "displaylogo": False,
            },
        )

        print(f"[PASS] {name}")

    profile = dataset_profile(df)

    profile["generated_at_utc"] = (
        datetime.now(timezone.utc).isoformat()
    )

    profile["generated_tables"] = len(tables)
    profile["generated_charts"] = len(charts)

    profile["analysis_notes"] = [
        "Currency is not explicitly specified.",
        "Financial analysis uses Order Date.",
        "Gross profit is not net profit.",
        "Outliers are flagged, not deleted.",
        "Factory metrics use supplied product mappings.",
        "Division mismatch is preserved.",
        "Shipping dates are not used for efficiency claims.",
        "Correlation does not establish causation.",
        "Gross margins use total profit divided by total sales.",
        "Monthly volatility uses population standard deviation.",
        "Distinct Order IDs are not assumed to be baskets.",
    ]

    report_path = EDA_ROOT / "eda_summary.json"

    report_path.write_text(
        json.dumps(
            profile,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print(" NASSAU INTELLIGENCE - ACTUAL EDA RESULTS")
    print("=" * 65)

    for key, value in profile.items():

        if key == "analysis_notes":
            continue

        label = key.replace("_", " ").title()

        print(f"{label:<40}: {value}")

    print("\n" + "=" * 65)
    print(f"Tables generated : {len(tables)}")
    print(f"Charts generated : {len(charts)}")
    print(f"Summary          : {report_path}")
    print("=" * 65)

    print("\n[PASS] Exploratory analysis completed.")


if __name__ == "__main__":
    main()
