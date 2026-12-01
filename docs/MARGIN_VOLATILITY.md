# Nassau Intelligence - Margin Volatility Analysis

Institution: Unified Mentor

## Objectives

- Analyze monthly and yearly financial performance.
- Measure historical product margin variability.
- Compare division-level financial stability.
- Identify highest and lowest margin periods.
- Calculate changes in revenue, profit and gross margin.
- Generate financial trend visualizations.

## Methodology

Monthly Gross Margin:
Monthly gross profit / monthly revenue x 100.

Margin Volatility:
Population standard deviation of observed monthly gross margins.

Margin Range:
Maximum monthly margin minus minimum monthly margin.

Margin Change:
Current margin minus previous consecutive-period margin.

Growth Rate:
(Current value - Previous value) / Previous value x 100.

## Exploratory Stability Categories

| Category | Margin Volatility |
|---|---|
| Constant observed margin | At most 0.00000001 pp |
| Low observed volatility | Above zero through 1 pp |
| Moderate observed volatility | Above 1 through 5 pp |
| High observed volatility | Above 5 pp |

These categories are analytical conventions, not industry benchmarks.

## Evidence Rules

- Fewer than two months means volatility is unavailable.
- Two to five observed months are limited evidence.
- Six or more months do not independently guarantee reliability.
- Missing months are not assigned zero margins.
- Growth comparisons require consecutive periods.
- Growth rates with nonpositive previous values are unavailable.
- Partial months or years may not be directly comparable.
- Month coverage uses the first-to-last observed month window.
- Low historical volatility does not guarantee future stability.
- Product mix changes may affect company-wide margins.
- Product margins may remain constant despite changing revenue.
- All financial periods use Order Date.
- Shipping dates remain excluded from financial trend calculations.

## Outputs

- Six analytical CSV tables.
- Seven interactive HTML charts.
- Volatility summary JSON.
- Automated verification XML.

## Reproduction

python -m scripts.run_volatility

## Testing

python -m pytest tests/test_volatility.py -v
