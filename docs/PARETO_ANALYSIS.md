# Nassau Intelligence - Revenue and Profit Pareto Analysis

Institution: Unified Mentor

## Objectives

- Identify products contributing 80 percent of revenue.
- Identify products contributing 80 percent of gross profit.
- Measure product portfolio dependency.
- Calculate individual and cumulative contributions.
- Compare top one, three and five product contributions.
- Generate interactive Pareto charts.
- Calculate internal portfolio concentration indices.

## Methodology

1. Aggregate financial values by product.
2. Sort products independently by revenue and gross profit.
3. Calculate individual contribution percentages.
4. Calculate cumulative contribution percentages.
5. Include the first product crossing the selected threshold.
6. Calculate core product counts and portfolio percentages.
7. Compare revenue and profit concentration.

## Formulas

Individual Contribution:
Product value / Total concentration base x 100.

Cumulative Contribution:
Running sum of individual contribution percentages.

Required Products Percentage:
Core product count / Total product count x 100.

Herfindahl-Hirschman Index:
Sum of squared percentage contributions.

Effective Product Count:
10000 / HHI.

## Interpretation Policies

- Revenue concentration uses total revenue.
- Profit concentration uses the positive gross-profit pool.
- All valid loss-making products remain in the analytical data.
- Negative gross profits are reported separately.
- Undefined concentration metrics remain unavailable.
- The 80 percent boundary is an analytical threshold.
- The number of products required is calculated from actual data.
- The analysis does not assume that the 80/20 rule always holds.
- HHI measures internal product dependency, not market competition.
- Historical financial concentration does not establish future losses.
- No product discontinuation is automatically recommended.

## Outputs

- Five analytical CSV tables.
- Four interactive HTML charts.
- Pareto summary JSON.
- Automated testing XML report.

## Reproduction

python -m scripts.run_pareto

## Testing

python -m pytest tests/test_pareto.py -v
