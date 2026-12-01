# Nassau Intelligence - Dashboard Modules

Institution: Unified Mentor

## Functional Pages

1. Executive Overview
2. Product Profitability
3. Division Performance
4. Cost and Margin Diagnostics
5. Profit Concentration
6. Margin Trends and Volatility
7. Factory and Regional Insights
8. Strategic Recommendations

## Global Controls

- Order date range
- Division
- Product search
- Gross margin review threshold

Every dashboard uses the selected dataset.

The margin threshold controls diagnostic flags.
It does not remove records from financial calculations.

Some pages have additional local controls.

## Design

- Shared dark design system
- Responsive CSS
- Animated KPI card entrance
- Interactive Plotly charts
- Reusable financial components
- CSV exports
- Reduced-motion support

## Financial Policies

- Historical financial data only
- Gross profit is not net profit
- Source currency remains unspecified
- Recommendations are evidence-based review indicators
- No guaranteed improvement claims
- No shipping efficiency claims from anomalous dates
- No invented financial metrics

## Verification

Automated page rendering and filter tests are included.

Manual desktop and mobile browser verification remains
part of the final UI and testing stages.

Factory map background assets may require internet access.

## Run

python -m streamlit run app.py