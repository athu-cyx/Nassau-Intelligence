# Nassau Intelligence

## Product Line Profitability & Margin Performance Analysis

**Unified Mentor | Data Analytics Project**

A financial intelligence platform built using Python, Streamlit,
Pandas, NumPy and Plotly.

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

Authorized users must obtain the original dataset and place it at
data/raw/Nassau Candy Distributor.csv.

Prepare the data:

    python -m scripts.prepare_data

## Run Application

    python -m streamlit run app.py

## Institution

Unified Mentor

## Data Privacy

Keep raw transactions, processed data and personal details private.
Review tracked files and data permissions before sharing a repository.

## Deployment

Streamlit Community Cloud. Check the deployed revision after each release.

## Decision methodology

The register groups actions by severity and area. Product actions within
a group are ordered by decreasing gross profit gap, then by name. The
evidence panel ranks across products and follows global filters. A gap
is max(0, target fraction × revenue − gross profit), computed per product.
Weighted margin is total gross profit divided by total revenue. A target
is a scenario assumption. Inspect the adjacent five-point scenarios too.

Negative profit requires immediate review. In the evidence panel a margin
shortfall of 20 percentage points or more is high priority. Smaller
shortfalls are medium. Fewer than ten lines indicate limited evidence.
A loss still warrants investigation when the sample is small.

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

Run from the repository root in the active environment with authorized data.

    python -m pytest tests -q
    python -m scripts.run_audit

Read reports/testing/final_audit.json for the run timestamp, source hashes,
check results and regression count. Confirm the run completed for the current
revision. Inspect the eight pages in a browser separately.
