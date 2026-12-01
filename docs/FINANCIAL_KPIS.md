# Nassau Intelligence - Financial KPI Engine

Institution: Unified Mentor

## Financial Metrics

| KPI | Formula |
|---|---|
| Revenue | Sum of Sales |
| Manufacturing Cost | Sum of Cost |
| Gross Profit | Sum of Gross Profit |
| Gross Margin | Total Gross Profit / Total Revenue x 100 |
| Profit per Unit | Total Gross Profit / Total Units |
| Revenue per Unit | Total Revenue / Total Units |
| Cost per Unit | Total Cost / Total Units |
| Revenue Contribution | Group Revenue / Selected Total Revenue x 100 |
| Profit Contribution | Group Profit / Selected Total Profit x 100 |
| Cost Ratio | Total Cost / Total Revenue x 100 |
| Margin Volatility | Population standard deviation of monthly margins |

## Calculation Policies

- Gross margins are revenue-weighted.
- Calculations use actual records.
- Undefined ratios remain unavailable rather than becoming zero.
- Valid negative profit records remain included.
- Profit contribution is unavailable when total profit is nonpositive.
- Per-unit KPIs require complete valid quantity data.
- Unit coverage is reported explicitly.
- Fewer than two observed months cannot establish margin volatility.
- Contribution denominators use the selected dataset.
- Product rankings are based on actual calculated values.
- Currency has not been explicitly specified.
- Gross profit must not be described as net profit.

## Generated Outputs

- reports/kpis/overall_kpis.json
- reports/kpis/product_kpis.csv
- reports/kpis/division_kpis.csv
- reports/kpis/factory_kpis.csv
- reports/kpis/region_kpis.csv
- reports/testing/kpi_tests.xml

## Reproduction

python -m scripts.run_kpis

## Automated Testing

python -m pytest tests/test_kpis.py -v
