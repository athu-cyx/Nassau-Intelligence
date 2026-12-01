import json
from datetime import datetime, timezone

from src.data.loader import (
    ROOT,
    load_processed_data,
)

from src.data.validation import validate_cleaned_data

from src.analytics.divisions import (
    analyze_divisions,
    division_margin_distribution,
    division_monthly_performance,
    division_analysis_summary,
)

from src.visualization.division_charts import (
    build_division_charts,
)


OUTPUT = ROOT / "reports" / "divisions"


def main():

    tables_dir = OUTPUT / "tables"
    charts_dir = OUTPUT / "charts"

    tables_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = load_processed_data()

    validate_cleaned_data(df)

    divisions = analyze_divisions(df)

    summary = division_analysis_summary(
        df,
        divisions,
    )

    tables = {
        "division_performance":
            divisions,

        "division_profit_ranking":
            divisions.sort_values(
                "Gross_Profit",
                ascending=False,
            ),

        "division_margin_ranking":
            divisions.sort_values(
                "Gross Margin (%)",
                ascending=False,
            ),

        "division_margin_distribution":
            division_margin_distribution(df),

        "division_monthly_performance":
            division_monthly_performance(df),

        "division_margin_review":
            divisions.loc[
                divisions["Structural Margin Risk Flag"]
            ],

        "division_contribution_analysis":
            divisions[
                [
                    "Division",
                    "Revenue",
                    "Gross_Profit",
                    "Revenue Contribution (%)",
                    "Profit Contribution (%)",
                    "Contribution Gap (pp)",
                    "Financial Efficiency Index",
                ]
            ],
    }

    for name, table in tables.items():

        table.to_csv(
            tables_dir / f"{name}.csv",
            index=False,
            encoding="utf-8",
        )

        print(f"[PASS] {name}: {len(table)} rows")

    charts = build_division_charts(
        df,
        divisions,
        summary["portfolio_margin_percent"],
    )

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

    (OUTPUT / "division_summary.json").write_text(
        json.dumps(
            summary,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 75)
    print(" DIVISION PERFORMANCE - ACTUAL FINANCIAL RESULTS")
    print("=" * 75)

    print(
        divisions[
            [
                "Division",
                "Revenue",
                "Gross_Profit",
                "Gross Margin (%)",
                "Contribution Gap (pp)",
                "Financial Efficiency Index",
            ]
        ].round(2).to_string(index=False)
    )

    print("\nFINANCIAL STATUS")

    print(
        divisions[
            [
                "Division",
                "Financial Status",
                "Structural Margin Risk Flag",
            ]
        ].to_string(index=False)
    )

    print("\n[PASS] Division analytical reports generated.")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
