# Nassau Intelligence - Cost and Margin Diagnostics

Institution: Unified Mentor

## Objectives

- Analyze manufacturing cost relative to revenue.
- Identify cost-heavy and margin-poor products.
- Compare product-level and order-line cost structures.
- Identify potential pricing inefficiencies.
- Flag repricing review candidates.
- Flag manufacturing cost negotiation candidates.
- Identify products requiring portfolio viability review.
- Generate illustrative financial improvement scenarios.

## Analytical Formulas

Cost Ratio:
Manufacturing Cost / Revenue x 100.

Margin Shortfall:
Maximum of zero and selected margin target minus actual margin.

Maximum Target Cost:
Revenue x (1 - Target Margin / 100).

Required Cost Reduction:
Maximum of zero and current cost minus maximum target cost.

Required Revenue at Current Cost:
Manufacturing Cost / (1 - Target Margin / 100).

Required Revenue Increase:
Additional revenue required to achieve the selected margin target
while holding cost and volume constant.

## Risk Classification

| Risk Level | Definition |
|---|---|
| Critical | Negative gross profit |
| High | Margin shortfall of at least 20 percentage points |
| Moderate | Positive margin shortfall below 20 percentage points |
| Low | Margin meets selected target |

The 20 percentage-point boundary is an exploratory analytical rule.
It is not a verified industry standard.

## Review Flags

Cost Heavy:
Cost ratio exceeds the selected portfolio cost ratio.

Margin Poor:
Product margin falls below the selected margin threshold.

Repricing Review:
Product margin falls below the selected threshold.

Cost Negotiation:
Both cost-heavy and margin-poor flags are present.

Portfolio Review:
Low sales, low gross profit and below-target margin.

## Important Limitations

- Cost ratio and gross margin are mathematically related.
- Review flags are diagnostic indicators, not causal evidence.
- Low margins do not independently establish incorrect pricing.
- Manufacturing cost is not total operating expenditure.
- Revenue scenarios hold manufacturing cost and volume constant.
- Cost scenarios hold revenue constant.
- Scenarios are illustrative, not forecasts or guaranteed savings.
- Cost reduction and revenue increase scenarios are alternatives.
- A 100 percent margin is unattainable at finite revenue if cost is positive.
- Portfolio review does not constitute a discontinuation decision.
- Additional demand, customer and operating cost data is necessary.
- Currency remains unspecified.

## Outputs

- Eight analytical CSV tables.
- Six interactive HTML charts.
- Diagnostics summary JSON.
- Automated diagnostic testing XML report.

## Reproduction

python -m scripts.run_diagnostics

## Testing

python -m pytest tests/test_diagnostics.py -v
