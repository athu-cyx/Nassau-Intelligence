import json
from datetime import datetime, timezone

from src.data.loader import ROOT, load_processed_data
from src.data.validation import validate_cleaned_data

from src.analytics.volatility import analyze_volatility

from src.visualization.volatility_charts import (
    build_volatility_charts,
)


OUTPUT = ROOT / "reports" / "volatility"


def main():

    tables_dir = OUTPUT / "tables"
    charts_dir = OUTPUT / "charts"

    tables_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = load_processed_data()

    validate_cleaned_data(df)

    tables, summary = analyze_volatility(df)

    for name, table in tables.items():

        table.to_csv(
            tables_dir / f"{name}.csv",
            index=False,
            encoding="utf-8",
        )

        print(f"[PASS] {name}: {len(table)} rows")

    charts = build_volatility_charts(tables)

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

    summary["methodology"] = [
        "Revenue-weighted margin for each period.",
        "Population standard deviation of monthly margins.",
        "At least two observed months required.",
        "Missing months are not treated as zero margins.",
        "Growth rates require consecutive periods.",
        "Growth rates require positive previous values.",
        "Stability categories are exploratory thresholds.",
        "Low historical volatility is not a forecast.",
        "Partial months and years require cautious comparison.",
    ]

    (OUTPUT / "volatility_summary.json").write_text(
        json.dumps(
            summary,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print(" NASSAU INTELLIGENCE - MARGIN VOLATILITY")
    print("=" * 65)

    for key, value in summary.items():

        if key != "methodology":
            print(f"{key:<43}: {value}")

    print("\nYEARLY FINANCIAL PERFORMANCE")

    print(
        tables["yearly_performance"][
            [
                "Period",
                "Revenue",
                "Gross_Profit",
                "Gross Margin (%)",
                "Revenue Growth (%)",
                "Gross Profit Growth (%)",
                "Margin Change (pp)",
            ]
        ].round(4).to_string(index=False)
    )

    print("\n[PASS] Margin volatility reports generated.")


if __name__ == "__main__":
    main()
