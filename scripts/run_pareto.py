import json

from datetime import datetime, timezone

from src.data.loader import ROOT, load_processed_data
from src.data.validation import validate_cleaned_data

from src.analytics.pareto import (
    analyze_concentration,
    dependency_indicators,
)

from src.visualization.pareto_charts import (
    build_pareto_charts,
)


OUTPUT = ROOT / "reports" / "pareto"


def main():

    tables_dir = OUTPUT / "tables"
    charts_dir = OUTPUT / "charts"

    tables_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = load_processed_data()

    validate_cleaned_data(df)

    revenue, profit, summary = (
        analyze_concentration(df, threshold=80)
    )

    tables = {
        "revenue_pareto": revenue,

        "profit_pareto": profit,

        "core_revenue_products": revenue.loc[
            revenue["Core Contributor"]
        ],

        "core_profit_products": profit.loc[
            profit["Core Contributor"]
        ],

        "dependency_indicators":
            dependency_indicators(summary),
    }

    for name, table in tables.items():

        table.to_csv(
            tables_dir / f"{name}.csv",
            index=False,
            encoding="utf-8",
        )

        print(f"[PASS] {name}: {len(table)} rows")

    charts = build_pareto_charts(
        revenue,
        profit,
        summary,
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

    summary["methodology_notes"] = [
        "Products are ranked independently by revenue and profit.",
        "The first product crossing the threshold is included.",
        "Valid negative profits remain in the analytical data.",
        "Profit concentration uses the positive-profit pool.",
        "HHI measures internal product portfolio concentration.",
        "HHI is not interpreted as market competition.",
        "Historical concentration is not a forecast.",
    ]

    (OUTPUT / "pareto_summary.json").write_text(
        json.dumps(
            summary,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print(" NASSAU INTELLIGENCE - PORTFOLIO CONCENTRATION")
    print("=" * 65)

    print(
        dependency_indicators(summary)
        .round(4)
        .to_string(index=False)
    )

    for key in ["revenue", "profit"]:

        values = summary[key]

        print(f"\n{key.upper()} CORE PRODUCTS")

        for position, name in enumerate(
            values["core_products"],
            start=1,
        ):

            print(f"{position}. {name}")

    print("\n[PASS] Pareto analytical reports generated.")


if __name__ == "__main__":
    main()
