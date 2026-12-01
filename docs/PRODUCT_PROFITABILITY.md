# Nassau Intelligence - Product Profitability

Institution: Unified Mentor

## Analytical Objectives

- Rank products by gross profit.
- Rank products by gross margin.
- Compare product revenue and profit contribution.
- Calculate profit per unit.
- Identify high-profit and high-margin products.
- Identify high-sales and low-margin products.
- Identify low-sales and low-profit products.
- Classify product performance.
- Identify margin risks.
- Provide evidence-based review recommendations.

## Classification Methodology

High sales:
Revenue greater than or equal to median product revenue.

High profit:
Gross profit greater than or equal to median product profit.

High margin:
Gross margin greater than or equal to the selected threshold.

Default margin threshold:
Revenue-weighted gross margin of the selected portfolio.

The user can override the margin threshold from 0 to 100 percent.

These are analytical comparison thresholds,
not established industry standards.

## Performance Categories

| Category | Definition |
|---|---|
| Star Product | High sales and high margin |
| Margin Risk | High sales and low margin |
| Growth Potential | Low sales and high margin |
| Underperformer | Low sales and low margin |

## Interpretation Policies

- Product classifications are relative to selected data.
- Product margins are calculated from aggregate profit and sales.
- Valid negative gross profits are retained.
- Products below the selected margin threshold are flagged.
- Fewer than ten records trigger an exploratory small-sample flag.
- High margins alone do not establish strong overall performance.
- Recommendations are decision-support indicators.
- No product is automatically recommended for discontinuation.
- Additional demand and operating cost evidence is required.

## Outputs

- Ten analytical CSV tables.
- Five interactive HTML charts.
- Product profitability summary JSON.
- Automated product profitability testing report.

## Reproduction

python -m scripts.run_profitability

## Automated Testing

python -m pytest tests/test_profitability.py -v
