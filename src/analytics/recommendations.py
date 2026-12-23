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

    _, _, concentration = analyze_concentration(df)

    divisions = analyze_divisions(df)
    regions = region_performance(df)

    actions = []

    def add(priority, area, entity, evidence, action, gap=0.0):

        actions.append({
            "_gap": gap,
            "Priority": priority,
            "Area": area,
            "Entity": entity,
            "Evidence": evidence,
            "Recommended Action": action,
        })

    for _, row in products.iterrows():

        name = row["Product Name"]
        margin = float(row["Gross Margin (%)"])

        gap = max(0.0, float(margin_threshold) * float(row["Revenue"]) / 100
                  - float(row["Gross_Profit"]))
        if row["Gross_Profit"] < 0:

            add(
                "Critical",
                "Product profitability",
                name,
                f"Gross loss: {row['Gross_Profit']:,.2f}",
                "Investigate losses and validate cost records.",
                gap=gap,
            )

        elif row["Margin Poor Flag"]:

            priority = (
                "High"
                if row["Risk Level"] == "High"
                else "Medium"
            )

            action = (
                "Review pricing, discounts and "
                "manufacturing costs."
            )

            if row["Portfolio Review Flag"]:
                action += (
                    " Assess demand and portfolio viability."
                )

            if row["Small Sample Flag"]:
                action += (
                    " Collect more observations before action."
                )

            add(
                priority,
                "Margin improvement",
                name,
                (
                    f"Margin {margin:.2f}% versus "
                    f"{margin_threshold:.2f}% target; "
                    f"{row['Margin Shortfall (pp)']:.2f} pp gap."
                ),
                action,
                gap=gap,
            )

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
        columns=columns + ["_gap"],
    )

    priority_order = {
        "Critical": 0,
        "High": 1,
        "Medium": 2,
        "Monitor": 3,
    }

    if not result.empty:

        result["_priority"] = (
            result["Priority"].map(priority_order)
        )

        result = (
            result.sort_values(
                ["_priority", "Area", "_gap", "Entity"],
                ascending=[True, True, False, True],
            )
            .drop(columns="_priority")
            .reset_index(drop=True)
        )

    return result.drop(columns="_gap")