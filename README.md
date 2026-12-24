# Nassau Intelligence

## Product Line Profitability & Margin Performance Analysis

**Unified Mentor | Data Analytics Project**

A financial intelligence platform built using Python, Streamlit,
Pandas, NumPy and Plotly.

[Open the dashboard](https://candy-financial-analytics.streamlit.app/) · [Release checks](docs/RELEASE.md)

High revenue can conceal weak margins. This dashboard helps managers identify
margin pressure, rank sourcing and pricing investigations and estimate the
exposure to concentrated product profits. The processed file contains 10,194
order lines from January 2024 through December 2025, covering 15 products
in three divisions. No currency is assigned.

![Executive overview](docs/screenshots/overview.png)

## Dashboard Modules

1. Executive Overview
2. Product Profitability
3. Division Performance
4. Cost & Margin Diagnostics
5. Profit Concentration
6. Margin Trends & Volatility
7. Factory & Regional Insights
8. Strategic Recommendations

## Verified Financial Results

| Indicator | Result |
|---|---:|
| Order Lines | 10,194 |
| Revenue | 141,783.63 |
| Gross Profit | 93,442.80 |
| Gross Margin | 65.91% |
| Products | 15 |
| Divisions | 3 |
| Automated checks | See the latest local audit report |

Source currency is unspecified.

## Features

- Premium dark interface
- Animated financial KPI cards
- Interactive charts
- Responsive layout
- Global filters
- Product search
- Pareto analysis
- Geographical analysis
- CSV exports
- Research paper generation
- Executive summary generation

## Installation

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

Run the app with the approved processed extract at data/processed/cleaned_orders.csv.
To regenerate the extract, authorized users can place the original dataset at
data/raw/Nassau Candy Distributor.csv.

Prepare the data with the following command.

    python -m scripts.prepare_data

## Run Application

    python -m streamlit run app.py

## Institution

Unified Mentor

## Data Privacy

Keep raw transactions, processed data and personal details private.
Review tracked files and data permissions before sharing a repository.

## Deployment

[Open the Streamlit dashboard](https://candy-financial-analytics.streamlit.app/)

Configure Streamlit Community Cloud with branch main, entry point app.py
and the dependencies pinned in requirements.txt. Verify that the deployment
can read the processed CSV, both reference CSVs and state_outlines.json.
Run the test suite before pushing. In a fresh browser session check the
factory map, product search, Reset filters and a filtered PDF export.

## Decision methodology

The register groups actions by business priority. Product actions within
a group are ordered by score, gap, area and name. The
evidence panel ranks across products and follows global filters. A gap
is max(0, target fraction × revenue − gross profit), computed per product.
Weighted margin is total gross profit divided by total revenue. A target
is a scenario assumption. Inspect the adjacent five-point scenarios too.

Losses are Critical. Monitor other shortfalls up to 0.25 pp. For larger
shortfalls, High starts at 60 points and Medium covers lower scores.
The score is rounded to two decimals. Change Policy in src/analytics/priority.py
to calibrate these management assumptions. The weights sum to 100.

| Factor | Points | Interpretation |
|---|---:|---|
| Individual gap | 70 | gap / (gap + 250), half weight at 250 source units |
| Margin shortfall | 12 | scales to full weight at 20 pp |
| Evidence volume | 6 | scales to full weight at 50 order lines |
| Unit completeness | 4 | share of lines with units |
| Revenue contribution | 4 | share of selected revenue |
| Positive profit contribution | 2 | share of positive product profit |
| Strategic designation | 2 | only IDs explicitly listed in strategic_ids |

No product is designated strategic by default. Scores are conditional on
the selected scope. The sample and coverage weights describe evidence
availability. They do not predict success. Recalibrate monetary thresholds
for a different scale or reporting period. Margin severity is reported
separately. A severe shortfall may affect very little revenue.

At 65%, nine products fall short by a combined 1,990.74 at fixed sales.
Lickable Wallpaper and Kazookles account for 93.93% of this gap.
These figures do not predict savings. Test any intervention against
comparable unchanged orders and measure net incremental profit and volume.

## Evaluation and limitations

For each shared product ID, compare the earlier year's below-target flag
with the later year's flag. Precision is the share of earlier flags that
persist. Recall is the share of later flags caught earlier. Undefined
ratios display N/A. At 65% in 2024–2025, eight of twelve matched products
were below in both years and four in neither. Three later-only products
were excluded. Stable margins can yield perfect persistence. This check
cannot establish that pricing or sourcing decisions caused a profit gain.

All 10,194 shipping durations exceed the 30-day screening threshold.
Verify source dates before drawing delivery or congestion conclusions.
Six Fizzy Lifting Drinks lines use Sugar while the supplied reference
lists Other. The source division is retained pending clarification.

## Verification

Generate any missing report fixtures before testing a fresh checkout.

    python -m scripts.run_eda
    python -m scripts.run_profitability
    python -m scripts.run_divisions
    python -m scripts.run_diagnostics
    python -m scripts.run_pareto
    python -m scripts.run_volatility
    python -m scripts.run_geography

Run from the repository root in the active environment with authorized data.

    python -m pytest tests -q
    python -m scripts.run_audit

Read reports/testing/final_audit.json for the run timestamp, source hashes,
check results and regression count. Confirm the run completed for the current
revision. Inspect the eight pages in a browser separately.

<!-- NASSAU-FINAL-METHODS -->
---

## Financial Analytics Methodology

### Financial KPI Calculations

| KPI | Calculation |
|---|---|
| Gross Profit | Sales - Manufacturing Cost |
| Gross Margin | 100 x Gross Profit / Sales |
| Profit per unit | Total Gross Profit / Total Units |
| Revenue Contribution | 100 x Product Revenue / Total Revenue |
| Profit Contribution | 100 x Product Profit / Total Profit |
| Cost Ratio | 100 x Manufacturing Cost / Sales |
| Margin Volatility | Population standard deviation of monthly margins |

Aggregate margins use total profit divided by total revenue.

### Profit per unit

Profit per unit measures gross profit generated per unit sold.

- Total gross profit = 93,442.80
- Total units sold = 38,654
- Profit per unit = 93,442.80 / 38,654
- Calculated result = 2.417416 approximately

The metric supports product comparisons across different
sales volumes. Zero denominators require explicit handling.

### Data Cleaning and Validation

The independent financial audit evaluates the following controls.

| Validation control | Purpose |
|---|---|
| Required columns | Detect schema changes |
| Unique row identifiers | Identify duplicate identifiers |
| Missing financial values | Protect calculation integrity |
| Numeric validation | Detect invalid and infinite values |
| Positive sales | Protect revenue-based ratios |
| Positive units | Protect unit profitability |
| Non-negative costs | Identify manufacturing cost anomalies |
| Profit reconciliation | Verify sales minus cost equals profit |
| Date validation | Support monthly aggregation |
| Product reconciliation | Match portfolio totals |
| Division reconciliation | Verify aggregate accuracy |

The reference processed dataset contains 10,194 order lines,
15 products, three divisions and 24 observed months.

Negative profit can represent a genuine financial loss and
requires investigation before exclusion.

### Verified Financial Results

| Metric | Value |
|---|---:|
| Revenue | 141,783.63 |
| Manufacturing cost | 48,340.83 |
| Gross profit | 93,442.80 |
| Gross margin | 65.9052% |
| Units sold | 38,654 |
| Monthly margin volatility | 0.514416 pp |

### Division Performance

| Division | Revenue | Profit | Margin |
|---|---:|---:|---:|
| Chocolate | 131,692.90 | 88,824.62 | 67.4483% |
| Other | 9,663.25 | 4,333.45 | 44.8446% |
| Sugar | 427.48 | 284.73 | 66.6066% |

### Pareto Concentration Analysis

Products are independently ranked by revenue and gross profit.
Cumulative contribution identifies the minimum number of
products required to reach 80% of each financial measure.

- Five products contribute 92.88% of revenue.
- Five products contribute 95.06% of gross profit.
- These products represent 33.33% of the portfolio.

This concentration creates exposure to product availability,
supplier disruption and demand fluctuations.

### Margin Volatility

Monthly gross margin is calculated using monthly aggregate
profit divided by monthly aggregate revenue.

The population standard deviation across 24 observed months
is approximately 0.514416 percentage points.

The population definition describes the complete observed period.

### Margin Risk and Sensitivity Analysis

The default 65% margin target is an illustrative management
assumption that can be adjusted through dashboard controls.

A product is flagged when its margin falls below the target.

Target profit = Revenue x Target margin / 100

Product gap = max(0, Target profit - Actual profit)

Portfolio gap = Sum of individual product gaps.

| Target | Products under review | Gap |
|---:|---:|---:|
| 0% | 0 | 0.00 |
| 40% | 1 | 389.55 |
| 50% | 4 | 513.88 |
| 60% | 6 | 1,477.10 |
| 65% | 9 | 1,990.74 |
| 70% | 12 | 6,142.18 |
| 80% | 14 | 19,984.10 |
| 90% | 15 | 34,162.47 |
| 100% | 15 | 48,340.83 |

The financial audit independently verified all nine thresholds.

These gaps assume unchanged revenue and represent hypothetical
improvement requirements. Realised gains depend on commercial
feasibility.

### Recommendation Methodology

| Financial observation | Suggested investigation |
|---|---|
| High revenue and weak margin | Pricing and discount review |
| High cost ratio | Supplier renegotiation |
| Low sales and low profit | Product assortment review |
| High profit concentration | Supply continuity planning |
| Unstable margins | Cost and demand investigation |

### Recommendation Evaluation Framework

Computational evaluation includes independent margin gap
calculations, threshold sensitivity, financial reconciliation
and boundary-condition testing.

Commercial effectiveness should be evaluated through controlled
pilots and comparable untreated groups where practical.

| Intervention | Success metric | Safeguard |
|---|---|---|
| Repricing | Incremental gross profit | Sales volume |
| Supplier negotiation | Realised cost savings | Quality |
| Promotion adjustment | Incremental contribution | Retention |
| Product review | Portfolio profit improvement | Replacement sales |

Historical transactions support financial diagnosis.
Actual intervention outcomes require additional observations.

### Research Limitations

- Findings represent a single distributor.
- The source currency is unspecified.
- Gross profit excludes unavailable operating expenses.
- Historical associations do not establish causality.
- Shipping-date anomalies limit logistics conclusions.
- Margin thresholds are adjustable management assumptions.
- Future profitability remains uncertain.

### Reading the executive dashboard

KPIs cover the selected dates. YoY measures the selected portion of the last
calendar year against matching observed months one year earlier, using the
same division and product search. The prior period can fall outside the date
selection. Missing months are excluded. Partial months need caution. Growth
requires a positive baseline. Hover over the help icons for exact amounts.
The executive PDF reflects the current selection.

Below Target counts every material numerical shortfall, including monitored
items. Product gaps up to 0.25 percentage points receive Monitor priority.
Losses take precedence. Price uplift assumes fixed unit cost and volume.
Cost reduction assumes fixed revenue. These two alternatives must not be added.
Evidence coverage is limited below 10 order lines, moderate for 10–49 and
stronger from 50. These operational thresholds do not measure causal confidence.

The next-month baseline uses the last three monthly totals. It requires
15 consecutive observed calendar months after excluding a partial first
month, with the selection ending on a month-end. For n historical one-step
absolute errors, the interval radius is the error at ascending rank
ceil(0.8 × (n + 1)). Coverage is illustrative, especially under seasonality.
