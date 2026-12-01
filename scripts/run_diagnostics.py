import json
from datetime import datetime, timezone

from src.data.loader import ROOT, load_processed_data
from src.data.validation import validate_cleaned_data

from src.analytics.cost_analysis import (
    analyze_cost_structure,
    risk_summary,
    diagnostic_summary,
)

from src.visualization.diagnostic_charts import (
    build_diagnostic_charts,
)


OUTPUT = ROOT / "reports" / "diagnostics"


def main():

    tables_dir = OUTPUT / "tables"
    charts_dir = OUTPUT / "charts"

    tables_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = load_processed_data()

    validate_cleaned_data(df)

    products, metadata = analyze_cost_structure(df)

    tables = {
        "product_cost_diagnostics":
            products,

        "cost_ratio_ranking":
            products.sort_values(
                "Cost Ratio (%)",
                ascending=False,
            ),

        "margin_risk_products":
            products.loc[
                products["Margin Poor Flag"]
            ],

        "repricing_review_candidates":
            products.loc[
                products["Repricing Review Flag"]
            ],

        "cost_negotiation_candidates":
            products.loc[
                products["Cost Negotiation Flag"]
            ],

        "portfolio_review_candidates":
            products.loc[
                products["Portfolio Review Flag"]
            ],

        "risk_summary":
            risk_summary(products),

        "financial_improvement_scenarios":
            products[
                [
                    "Product ID",
                    "Product Name",
                    "Revenue",
                    "Total_Cost",
                    "Gross Margin (%)",
                    "Maximum Target Cost",
                    "Required Cost Reduction",
                    "Required Cost Reduction (%)",
                    "Target Revenue at Current Cost",
                    "Required Revenue Increase",
                    "Required Revenue Increase (%)",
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

    charts = build_diagnostic_charts(
        df,
        products,
        metadata,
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

    summary = diagnostic_summary(
        products,
        metadata,
    )

    summary["generated_tables"] = len(tables)
    summary["generated_charts"] = len(charts)

    summary["generated_at_utc"] = (
        datetime.now(timezone.utc).isoformat()
    )

    summary["scenario_disclaimer"] = (
        "Illustrative calculations, not forecasts. "
        "Demand response and additional operating costs "
        "are not modeled."
    )

    (OUTPUT / "diagnostics_summary.json").write_text(
        json.dumps(
            summary,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 72)
    print(" COST & MARGIN DIAGNOSTICS - ACTUAL RESULTS")
    print("=" * 72)

    print(
        products[
            [
                "Product Name",
                "Revenue",
                "Total_Cost",
                "Gross Margin (%)",
                "Cost Ratio (%)",
                "Risk Level",
            ]
        ].round(2).to_string(index=False)
    )

    print("\nDIAGNOSTIC SUMMARY")

    for key, value in summary.items():

        print(
            f"{key.replace('_', ' ').title():<38}: "
            f"{value}"
        )

    print("\n[PASS] Cost diagnostics reports generated.")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
