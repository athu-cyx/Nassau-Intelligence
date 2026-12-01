import json
from datetime import datetime, timezone

from src.data.loader import ROOT, load_processed_data
from src.data.validation import validate_cleaned_data

from src.analytics.kpis import (
    calculate_kpis,
    build_kpi_tables,
)


OUTPUT = ROOT / "reports" / "kpis"


def main():

    OUTPUT.mkdir(
        parents=True,
        exist_ok=True,
    )

    df = load_processed_data()

    validate_cleaned_data(df)

    print(f"\n[PASS] Validated {len(df):,} records")

    metrics = calculate_kpis(df)

    metrics["generated_at_utc"] = (
        datetime.now(timezone.utc).isoformat()
    )

    metrics["currency"] = "Unspecified"

    metrics["profit_definition"] = (
        "Gross profit before additional operating expenses"
    )

    metrics["contribution_denominator"] = (
        "Total revenue or total gross profit "
        "of the selected dataset"
    )

    metrics["volatility_definition"] = (
        "Population standard deviation of observed "
        "monthly gross margins, in percentage points"
    )

    (OUTPUT / "overall_kpis.json").write_text(
        json.dumps(
            metrics,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    tables = build_kpi_tables(df)

    for name, table in tables.items():

        path = OUTPUT / f"{name}.csv"

        table.to_csv(
            path,
            index=False,
            encoding="utf-8",
        )

        print(f"[PASS] {name}: {len(table)} rows")

    print("\n" + "=" * 60)
    print(" NASSAU INTELLIGENCE - FINANCIAL KPIs")
    print("=" * 60)

    for label, key in [
        ("Total Revenue", "total_revenue"),
        ("Manufacturing Cost", "total_cost"),
        ("Gross Profit", "gross_profit"),
        ("Gross Margin (%)", "gross_margin_percent"),
        ("Cost Ratio (%)", "cost_ratio_percent"),
        ("Units Sold", "total_units"),
        ("Profit per Unit", "profit_per_unit"),
        ("Revenue per Unit", "revenue_per_unit"),
        ("Cost per Unit", "cost_per_unit"),
        ("Distinct Order IDs", "distinct_order_ids"),
        ("Margin Volatility (pp)", "margin_volatility_pp"),
        ("Unit Data Coverage (%)", "unit_data_coverage_percent"),
    ]:

        value = metrics[key]

        display = (
            f"{value:,.4f}"
            if isinstance(value, float)
            else str(value)
        )

        print(f"{label:<32}: {display}")

    print("=" * 60)

    print("\n[PASS] KPI summary generated")
    print(f"[PASS] {len(tables)} financial KPI tables generated")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
