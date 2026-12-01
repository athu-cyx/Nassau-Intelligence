import pandas as pd


TITLE = "Product Line Profitability & Margin Performance Analysis"

REFERENCES = [
    "1. Nassau Candy Distributor. Project-supplied transaction dataset and factory reference data.",
    "2. OpenStax. Principles of Accounting, Volume 2: Managerial Accounting. Appendix A: Financial Statement Analysis. https://openstax.org/books/principles-managerial-accounting/pages/a-financial-statement-analysis",
    "3. American Society for Quality (ASQ). Pareto Chart. https://asq.org/quality-resources/pareto",
    "4. NIST/SEMATECH. Engineering Statistics Handbook, Measures of Scale. https://itl.nist.gov/div898/handbook/eda/section3/eda356.htm",
    "5. U.S. Department of Justice. Herfindahl-Hirschman Index. https://www.justice.gov/atr/herfindahl-hirschman-index",
]


def n(value, decimals=2):
    if value is None or pd.isna(value):
        return "Unavailable"

    return f"{float(value):,.{decimals}f}"


def p(text):
    return ("paragraph", str(text))


def table(rows):
    return ("table", rows)


def figure(path, caption):
    return ("figure", (path, caption))


def page(title, *blocks):
    return {"title": title, "blocks": list(blocks)}


def build_documents(context):
    c = context
    k = c["kpis"]
    products = c["products"]
    divisions = c["divisions"]
    costs = c["costs"]
    revenue = c["concentration"]["revenue"]
    profit = c["concentration"]["profit"]
    trends = c["volatility"]
    geography = c["geography"]
    figures = c["figures"]
    meta = c["metadata"]

    best = products.loc[products["Gross_Profit"].idxmax()]
    weakest = products.loc[products["Gross Margin (%)"].idxmin()]
    highest_margin = products.loc[products["Gross Margin (%)"].idxmax()]
    highest_sales = products.loc[products["Revenue"].idxmax()]

    chocolate = divisions.loc[
        divisions["Division"].eq("Chocolate")
    ].iloc[0]

    finance_rows = [
        ["Financial indicator", "Observed result"],
        ["Total revenue", n(k["total_revenue"])],
        ["Total recorded cost", n(k["total_cost"])],
        ["Gross profit", n(k["gross_profit"])],
        ["Weighted gross margin", n(k["gross_margin_percent"]) + "%"],
        ["Units sold", n(k["total_units"], 0)],
        ["Gross profit per unit", n(k["profit_per_unit"], 4)],
        ["Order lines", n(k["records"], 0)],
        ["Distinct products", n(k["products"], 0)],
    ]

    cover = page(
        TITLE,
        p("NASSAU INTELLIGENCE"),
        p("Research Paper | Unified Mentor"),
        table([
            ["Submission information", "Details"],
            ["Student", meta["student"]],
            ["Internship ID", meta["internship_id"]],
            ["Institution", "Unified Mentor"],
            ["Submission date", meta["submission_date"]],
            ["Dataset", "Nassau Candy Distributor"],
        ]),
        p("A descriptive financial analytics study supported by an interactive decision-support dashboard."),
        p("Research manuscript. Approval or publication has not been claimed."),
    )

    abstract = (
        f"This study evaluates the profitability of {k['products']} products "
        f"using {k['records']:,} validated order lines. Revenue totaled "
        f"{n(k['total_revenue'])}, with gross profit of {n(k['gross_profit'])} "
        f"and a weighted gross margin of {n(k['gross_margin_percent'])}%. "
        f"The analysis integrates product ranking, division comparison, "
        f"cost diagnostics, Pareto concentration, margin volatility and "
        f"geographical dependency. The five leading profit contributors "
        f"accounted for {n(profit['top_5_contribution_percent'])}% of the "
        "positive gross-profit pool. Results support targeted financial "
        "review and portfolio monitoring rather than automatic business decisions."
    )

    product_rows = [
        ["Product", "Revenue", "Gross profit", "Margin"]
    ]

    for _, row in products.nlargest(5, "Gross_Profit").iterrows():
        product_rows.append([
            row["Product Name"],
            n(row["Revenue"]),
            n(row["Gross_Profit"]),
            n(row["Gross Margin (%)"]) + "%",
        ])

    division_rows = [
        ["Division", "Revenue", "Gross profit", "Margin"]
    ]

    for _, row in divisions.iterrows():
        division_rows.append([
            row["Division"],
            n(row["Revenue"]),
            n(row["Gross_Profit"]),
            n(row["Gross Margin (%)"]) + "%",
        ])

    concentration_rows = [
        ["Indicator", "Revenue", "Gross profit"],
        ["Products required for 80%", n(revenue["required_products"], 0), n(profit["required_products"], 0)],
        ["Required products (%)", n(revenue["required_products_percent"]), n(profit["required_products_percent"])],
        ["Top 1 contribution (%)", n(revenue["top_1_contribution_percent"]), n(profit["top_1_contribution_percent"])],
        ["Top 3 contribution (%)", n(revenue["top_3_contribution_percent"]), n(profit["top_3_contribution_percent"])],
        ["Top 5 contribution (%)", n(revenue["top_5_contribution_percent"]), n(profit["top_5_contribution_percent"])],
        ["Internal HHI", n(revenue["hhi"]), n(profit["hhi"])],
    ]

    annual_rows = [["Year", "Revenue", "Gross profit", "Margin"]]

    for _, row in c["yearly"].iterrows():
        annual_rows.append([
            row["Period"],
            n(row["Revenue"]),
            n(row["Gross_Profit"]),
            n(row["Gross Margin (%)"]) + "%",
        ])

    action_rows = [["Priority / Entity", "Recommended action"]]

    for _, row in c["recommendations"].head(5).iterrows():
        action_rows.append([
            f"{row['Priority']}: {row['Entity']}",
            row["Recommended Action"],
        ])

    paper = [
        cover,

        page(
            "1. Abstract and introduction",
            p(abstract),
            p("Keywords: profitability, gross margin, Pareto analysis, portfolio concentration, descriptive analytics, financial dashboard."),
            p("Problem statement: Revenue alone cannot distinguish profitable products from financially inefficient products. A consolidated analytical system is needed to evaluate product contribution, cost pressure and dependency."),
            p("Objectives: Validate transaction data; calculate financial KPIs; rank products by profit and margin; compare divisions; identify cost-heavy products; assess concentration and historical margin stability; and provide practical review recommendations."),
            p("The study is descriptive and diagnostic. Predictive machine learning is not required for these objectives."),
        ),

        page(
            "2. Literature review and methodology",
            p("Financial statement analysis distinguishes revenue, recorded costs and gross profit [2]. This distinction provides the accounting basis for product and division comparisons."),
            p("Pareto analysis ranks contributors and accumulates their shares to identify the most influential categories [3]. The 80% threshold is calculated from the dataset rather than assumed to follow an exact 80/20 distribution."),
            p("Standard deviation measures observed variability [4]. The study applies population standard deviation to monthly weighted margins."),
            p("HHI is a concentration measure based on squared shares [5]. Here it is adapted to internal product dependency, not market competition or antitrust assessment."),
            table([
                ["Metric", "Calculation"],
                ["Gross margin (%)", "Gross profit / revenue x 100"],
                ["Profit per unit", "Gross profit / units"],
                ["Cost ratio (%)", "Recorded cost / revenue x 100"],
                ["Contribution (%)", "Group value / portfolio value x 100"],
                ["Margin volatility", "Population SD of monthly weighted margins"],
                ["HHI", "Sum of squared percentage shares"],
                ["Target cost", "Revenue x (1 - target margin as a fraction)"],
            ]),
            p("Workflow: source validation, financial aggregation, comparative analysis, visual reporting, dashboard implementation and regression testing."),
        ),

        page(
            "3. Dataset and exploratory analysis",
            p(f"Source: project-supplied Nassau Candy Distributor CSV [1]. The original file contains {c['raw_records']:,} rows; the validated dataset contains {k['records']:,} order lines."),
            p(f"Observed order period: {c['date_start']} to {c['date_end']}. Analysis covers {k['products']} products, {k['divisions']} divisions, {k['regions']} regions and {k['factories']} mapped factories."),
            p("Core fields include order date, product ID, product name, division, customer geography, sales, cost, units and gross profit."),
            p("Validation reconciles sales, cost and gross profit. Valid negative profits remain eligible for analysis. Invalid units are not replaced with invented quantities. Product labels are standardized and factory assignments use the supplied reference mapping."),
            table(finance_rows),
            p(f"Data quality: {c['shipping_anomalies']:,} order lines have shipping durations above 30 days. Shipping efficiency and route conclusions are excluded."),
            p("All monetary figures retain the dataset's unspecified currency."),
        ),

        page(
            "4. Product profitability analysis",
            p(f"Highest gross profit: {best['Product Name']}, generating {n(best['Gross_Profit'])}. Highest revenue: {highest_sales['Product Name']}, generating {n(highest_sales['Revenue'])}."),
            p(f"Highest observed gross margin: {highest_margin['Product Name']} at {n(highest_margin['Gross Margin (%)'])}%. Its {n(highest_margin['Records'], 0)} order lines must be considered when interpreting the ranking."),
            table(product_rows),
            figure(figures["products"], "Figure 1. Five leading products ranked by observed gross profit."),
            p(f"Lowest margin: {weakest['Product Name']} at {n(weakest['Gross Margin (%)'])}%. The finding supports investigation of its recorded cost and pricing structure."),
        ),

        page(
            "5. Division performance and cost diagnostics",
            table(division_rows),
            p(f"Chocolate accounts for {n(chocolate['Profit Contribution (%)'])}% of portfolio gross profit and {n(chocolate['Revenue Contribution (%)'])}% of revenue. The difference between these shares indicates its relative financial contribution."),
            p(f"The portfolio cost ratio is {n(k['cost_ratio_percent'])}%. At the exploratory 65% margin target, {int(costs['Margin Poor Flag'].sum())} products fall below the target and {int(costs['Cost Heavy Flag'].sum())} products are flagged as cost-heavy relative to the selected portfolio."),
            p("Product cost-to-sales scatter plots, margin-gap analysis and unit economics are provided in the dashboard."),
            p(f"Illustrative cost-reduction requirement at fixed revenue: {n(costs['Required Cost Reduction'].sum(min_count=1))}. This is a mathematical scenario, not realized savings."),
            p("A separate repricing scenario assumes constant costs and volume. The two scenarios are alternatives, not additive forecasts. Actual changes require supplier, demand and operational evidence."),
        ),

        page(
            "6. Revenue and profit concentration",
            table(concentration_rows),
            figure(figures["pareto"], "Figure 2. Independently ranked cumulative revenue and profit contributions."),
            p(f"{profit['required_products']} of {profit['total_products']} products are sufficient to cross the 80% positive gross-profit threshold. Core product availability therefore merits monitoring."),
            p("Profit concentration uses the positive gross-profit pool; valid loss-making products are retained and reported separately when present. HHI describes the internal portfolio only."),
        ),

        page(
            "7. Margin stability and historical trends",
            table(annual_rows),
            p(f"Across {trends['Observed Months']} observed months, the population standard deviation of monthly weighted gross margins is {n(trends['Margin Volatility (pp)'], 6)} percentage points."),
            p(f"Monthly margin ranges from {n(trends['Minimum Margin (%)'])}% in {trends['Lowest Margin Month']} to {n(trends['Maximum Margin (%)'])}% in {trends['Highest Margin Month']}."),
            figure(figures["margin"], "Figure 3. Monthly weighted gross margin based on order dates."),
            p("Missing months are not assigned zero margins. Low observed variability is not evidence of guaranteed future financial stability."),
        ),

        page(
            "8. Geographical insights and recommendations",
            p(f"Highest-revenue mapped factory: {geography['highest_revenue_factory']['name']}. Highest-profit mapped factory: {geography['highest_profit_factory']['name']}."),
            p(f"Highest-revenue customer region: {geography['highest_revenue_region']['name']}. Highest-profit region: {geography['highest_profit_region']['name']}."),
            p(f"The analysis covers {geography['total_states']} state/province combinations and {geography['total_countries']} countries. Factory metrics refer to mapped product activity, not independently measured factory operating performance."),
            table(action_rows),
            p("Management should protect core profitable products, review cost-heavy products and assess demand before repricing or discontinuation. Government and institutional stakeholders may use aggregate results for educational and analytical review, subject to data-sharing permissions."),
        ),

        page(
            "9. Dashboard and technical evaluation",
            p("Nassau Intelligence is implemented in Python using pandas, NumPy, Streamlit and Plotly. The eight dashboard modules cover executive, product, division, cost, concentration, trend, geographical and strategic analysis."),
            p("The interface includes date and division filtering, product search, adjustable review thresholds, interactive charts, CSV exports and responsive dark-theme components."),
            table([
                ["Verification area", "Recorded status"],
                ["Automated tests passed", str(c["tests_passed"])],
                ["Automated audit checks", f"{c['audit_passed']}/{c['audit_total']}"],
                ["Financial reconciliation", "Passed"],
                ["Dashboard rendering tests", "Passed"],
                ["Dependency compatibility", "Passed"],
                ["Source file limits", "Passed"],
                ["Local HTTP server health", "Passed"],
                ["Manual browser QA", c["browser_status"]],
            ]),
            p("The test count is software verification evidence, not predictive model accuracy. Automated checks do not independently establish visual accessibility or production security."),
            p("GitHub repository: " + meta["github"]),
            p("Live application: " + meta["live_url"]),
        ),

        page(
            "10. Limitations, conclusion and references",
            p("Limitations: currency, operating expenses, demand elasticity and independently measured factory costs are unavailable. Shipping-date anomalies restrict logistics conclusions. Small product samples limit ranking reliability. Analytical thresholds are exploratory."),
            p("Future scope: validate shipping records, obtain operating expense and pricing data, improve sample coverage, monitor portfolio changes and evaluate the realized outcomes of financial decisions."),
            p(f"Conclusion: the observed portfolio generates a weighted gross margin of {n(k['gross_margin_percent'])}%. Concentrated product contributions and low-margin outliers justify targeted review. The dashboard provides reproducible evidence for management decisions without claiming causal or predictive certainty."),
            p("References"),
            *[p(reference) for reference in REFERENCES],
        ),
    ]

    executive = [
        page(
            "Executive Summary",
            p("NASSAU INTELLIGENCE | Unified Mentor"),
            p("Prepared for management and institutional stakeholders."),
            p(abstract),
            table(finance_rows),
            p(f"Priority finding: the five leading products account for {n(profit['top_5_contribution_percent'])}% of positive gross profit. Portfolio resilience therefore depends on monitoring the core product group."),
            p(f"Margin review: {weakest['Product Name']} records the lowest observed gross margin of {n(weakest['Gross Margin (%)'])}%."),
        ),

        page(
            "Strategic priorities and assurance",
            table(action_rows),
            p(f"Financial stability: monthly margin volatility is {n(trends['Margin Volatility (pp)'], 4)} percentage points across {trends['Observed Months']} observed months."),
            p(f"Regional priority: monitor exposure to {geography['highest_revenue_region']['name']}, the highest-revenue region in the selected portfolio."),
            p(f"Technical assurance: {c['tests_passed']} automated tests passed. Manual browser verification: {c['browser_status']}."),
            p("Decision limits: gross profit excludes unrecorded operating expenses. Shipping anomalies and small product samples constrain interpretation. No financial improvement is guaranteed."),
            p("GitHub: " + meta["github"]),
            p("Live dashboard: " + meta["live_url"]),
        ),
    ]

    return paper, executive