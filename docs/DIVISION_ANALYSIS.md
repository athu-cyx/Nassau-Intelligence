# Nassau Intelligence - Division Performance Analysis

Institution: Unified Mentor

## Objectives

- Compare division revenue, cost and gross profit.
- Calculate weighted gross margins.
- Calculate average product margins.
- Calculate average transaction margins.
- Analyze product margin distributions.
- Identify revenue versus profit contribution imbalances.
- Compare relative financial efficiency.
- Identify potential structural margin issues.
- Generate monthly division performance reports.

## Analytical Formulas

Weighted Gross Margin:
Total division gross profit / total division revenue x 100.

Average Product Margin:
Arithmetic mean of individual product gross margins.

Average Transaction Margin:
Arithmetic mean of transaction-level gross margins.

Margin Gap:
Division weighted margin minus portfolio weighted margin.

Contribution Gap:
Division profit contribution minus division revenue contribution.

Financial Efficiency Index:
Division weighted gross margin / portfolio weighted gross margin.

## Interpretation

Efficiency index greater than one indicates above-portfolio margin.

Efficiency index below one indicates below-portfolio margin.

An index of one represents the portfolio baseline.

Below-portfolio margin is an exploratory screening indicator,
not proof of structural inefficiency or financial loss.

Product margin distributions contain one observation per product.

Transaction margin spread is cross-sectional and is not
equivalent to time-based margin volatility.

The original CSV division classification is preserved.

Financial analysis uses Order Date.

Manufacturing cost does not include unobserved operating expenses.

Currency remains unspecified.

## Outputs

- Seven analytical CSV tables.
- Six interactive HTML charts.
- Division summary JSON.
- Automated verification XML report.

## Reproduction

python -m scripts.run_divisions

## Testing

python -m pytest tests/test_divisions.py -v
