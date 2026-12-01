import json
from datetime import datetime, timezone

from src.data.loader import ROOT, load_processed_data
from src.data.validation import validate_cleaned_data

from src.analytics.geography import analyze_geography

from src.visualization.geography_charts import (
    build_geography_charts,
)


OUTPUT = ROOT / "reports/geography"


def main():

    tables_dir = OUTPUT / "tables"
    charts_dir = OUTPUT / "charts"

    tables_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = load_processed_data()

    validate_cleaned_data(df)

    tables, summary = analyze_geography(df)

    for name, table in tables.items():

        table.to_csv(
            tables_dir / f"{name}.csv",
            index=False,
            encoding="utf-8",
        )

        print(f"[PASS] {name}: {len(table)} rows")

    charts = build_geography_charts(tables)

    for name, figure in charts.items():

        figure.write_html(
            charts_dir / f"{name}.html",
            include_plotlyjs=True,
            full_html=True,
            config={
                "responsive": True,
                "displaylogo": False,
            },
        )

        print(f"[PASS] {name}")

    summary["generated_tables"] = len(tables)
    summary["generated_charts"] = len(charts)

    summary["generated_at_utc"] = (
        datetime.now(timezone.utc).isoformat()
    )

    summary["methodology_notes"] = [
        "Factory coordinates use supplied reference data.",
        "Factory metrics represent mapped product activity.",
        "Regional metrics represent customer locations.",
        "Revenue dependency is a financial screening indicator.",
        "The default 20 percent threshold is exploratory.",
        "Geographical concentration does not measure congestion.",
        "Shipping anomalies prevent delivery-efficiency claims.",
        "Factory operating expenses are not independently measured.",
        "Gross margin uses total profit divided by total revenue.",
        "Currency remains unspecified.",
    ]

    (OUTPUT / "geography_summary.json").write_text(
        json.dumps(
            summary,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    for key, label in [
        ("factory_performance", "Factory"),
        ("region_performance", "Region"),
        ("state_performance", "Location"),
        ("country_performance", "Country/Region"),
    ]:

        print("\n" + "=" * 70)
        print(key.replace("_", " ").upper())
        print("=" * 70)

        print(
            tables[key][
                [
                    label,
                    "Revenue",
                    "Gross_Profit",
                    "Gross Margin (%)",
                    "Revenue Contribution (%)",
                ]
            ].head(15).round(2).to_string(index=False)
        )

    print("\nGEOGRAPHICAL CONCENTRATION")

    print(
        tables["geographical_concentration"]
        .round(4)
        .to_string(index=False)
    )

    print("\n[PASS] Factory and regional reports generated.")


if __name__ == "__main__":
    main()
