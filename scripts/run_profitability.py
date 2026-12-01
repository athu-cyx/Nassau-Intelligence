import json
from datetime import datetime, timezone

from src.data.loader import (
    ROOT,
    load_processed_data,
)

from src.data.validation import (
    validate_cleaned_data,
)

from src.analytics.profitability import (
    analyze_products,
    product_leaderboard,
    product_analysis_summary,
    performance_category_summary,
)

from src.visualization.product_charts import (
    build_product_charts,
)


OUTPUT = ROOT / "reports" / "products"


def main():

    tables_dir = OUTPUT / "tables"
    charts_dir = OUTPUT / "charts"

    tables_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    charts_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    df = load_processed_data()

    validate_cleaned_data(df)

    products, thresholds = analyze_products(df)

    tables = {
        "product_profitability": products,

        "profit_leaderboard":
            product_leaderboard(
                df, "Gross_Profit"
            ),

        "margin_leaderboard":
            product_leaderboard(
                df, "Gross Margin (%)"
            ),

        "revenue_leaderboard":
            product_leaderboard(
                df, "Revenue"
            ),

        "profit_per_unit_leaderboard":
            product_leaderboard(
                df, "Profit per Unit"
            ),

        "high_profit_high_margin":
            products.loc[
                products["High Profit High Margin"]
            ],

        "high_sales_low_margin":
            products.loc[
                products["High Sales Low Margin"]
            ],

        "low_sales_low_profit":
            products.loc[
                products["Low Sales Low Profit"]
            ],

        "margin_risk_products":
            products.loc[
                products["Margin Risk Flag"]
            ],

        "category_summary":
            performance_category_summary(products),
    }

    for name, table in tables.items():

        table.to_csv(
            tables_dir / f"{name}.csv",
            index=False,
            encoding="utf-8",
        )

        print(f"[PASS] {name}: {len(table)} rows")

    charts = build_product_charts(
        products,
        thresholds,
    )

    for name, chart in charts.items():

        chart.write_html(
            charts_dir / f"{name}.html",
            include_plotlyjs=True,
            full_html=True,
            config={
                "responsive": True,
                "displaylogo": False,
            },
        )

        print(f"[PASS] {name}")

    summary = product_analysis_summary(
        products,
        thresholds,
    )

    summary["generated_tables"] = len(tables)
    summary["generated_charts"] = len(charts)

    summary["generated_at_utc"] = (
        datetime.now(timezone.utc).isoformat()
    )

    (OUTPUT / "product_analysis_summary.json").write_text(
        json.dumps(
            summary,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print(" PRODUCT PROFITABILITY ANALYSIS")
    print("=" * 65)

    for key, value in summary.items():

        print(
            f"{key.replace('_', ' ').title():<38}: "
            f"{value}"
        )

    print("\nPRODUCT PERFORMANCE CLASSIFICATION")

    print(
        products[
            [
                "Product Name",
                "Revenue",
                "Gross_Profit",
                "Gross Margin (%)",
                "Performance Category",
            ]
        ].round(2).to_string(index=False)
    )

    print("\n[PASS] Product analysis completed.")
    print(f"Reports: {OUTPUT}")


if __name__ == "__main__":
    main()
