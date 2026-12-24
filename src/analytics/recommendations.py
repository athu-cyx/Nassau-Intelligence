from src.analytics.brief import intervention
from src.analytics.priority import assess, ORDER
import pandas as pd

from src.analytics.cost_analysis import (
    analyze_cost_structure,
)

from src.analytics.pareto import (
    analyze_concentration,
)

from src.analytics.divisions import (
    analyze_divisions,
)

from src.analytics.geography import (
    region_performance,
)


def build_recommendations(df, margin_threshold=65):

    products, metadata = analyze_cost_structure(
        df,
        margin_threshold=margin_threshold,
    )

    if "Priority" not in products:
        products = assess(products, margin_threshold)
    _, _, concentration = analyze_concentration(df)

    divisions = analyze_divisions(df)
    regions = region_performance(df)

    actions = []

    def add(priority, area, entity, evidence, action, gap=0.0, score=0.):

        actions.append({
            "_gap": gap, "_score": score,
            "Priority": priority,
            "Area": area,
            "Entity": entity,
            "Evidence": evidence,
            "Recommended Action": action,
        })

    for _, row in products.iterrows():

        name = row["Product Name"]

        gap = max(0.0, float(margin_threshold) * float(row["Revenue"]) / 100
                  - float(row["Gross_Profit"]))
        if row["Gross_Profit"] < 0 or row["Margin Poor Flag"]:
            priority, evidence, action = intervention(row, margin_threshold)
            area = "Product profitability" if row["Gross_Profit"] < 0 else "Margin improvement"
            add(priority, area, name, evidence, action, gap=gap,
                score=row.Score)

    profit = concentration["profit"]

    if profit["available"]:

        add(
            "Monitor",
            "Portfolio concentration",
            "Core profit contributors",
            (
                f"{profit['required_products']} of "
                f"{profit['total_products']} products "
                f"generate {profit['core_contribution_percent']:.2f}% "
                "of the positive gross-profit pool."
            ),
            (
                "Protect availability of core products and "
                "assess diversification opportunities."
            ),
        )

    for _, row in divisions.loc[
        divisions["Structural Margin Risk Flag"]
    ].iterrows():

        add(
            "Medium",
            "Division performance",
            row["Division"],
            (
                f"Portfolio margin gap: "
                f"{row['Margin Gap (pp)']:.2f} pp."
            ),
            "Review division product mix and cost structures.",
        )

    for _, row in regions.loc[
        regions["Revenue Dependency Flag"]
    ].iterrows():

        add(
            "Monitor",
            "Geographical dependency",
            row["Region"],
            (
                f"Revenue contribution: "
                f"{row['Revenue Contribution (%)']:.2f}%."
            ),
            (
                "Monitor regional demand and assess "
                "concentration exposure."
            ),
        )

    if not products.empty:

        best = products.loc[
            products["Gross_Profit"].idxmax()
        ]

        if best["Gross_Profit"] > 0:

            add(
                "Monitor",
                "Profit protection",
                best["Product Name"],
                (
                    f"Leading gross profit: "
                    f"{best['Gross_Profit']:,.2f}."
                ),
                "Maintain availability and protect gross margin.",
            )

    columns = [
        "Priority",
        "Area",
        "Entity",
        "Evidence",
        "Recommended Action",
    ]

    result = pd.DataFrame(
        actions,
        columns=columns + ["_gap", "_score"],
    )

    priority_order = ORDER

    if not result.empty:

        result["_priority"] = (
            result["Priority"].map(priority_order)
        )

        result = (
            result.sort_values(
                ["_priority", "_score", "_gap", "Area", "Entity"],
                ascending=[True, False, False, True, True],
            )
            .drop(columns="_priority")
            .reset_index(drop=True)
        )

    return result.drop(columns=["_gap", "_score"])