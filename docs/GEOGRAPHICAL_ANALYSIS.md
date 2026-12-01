# Nassau Intelligence - Factory and Regional Analytics

Institution: Unified Mentor

## Objectives

- Analyze factory-wise mapped product profitability.
- Compare regional financial performance.
- Analyze state and province revenue contributions.
- Identify geographical financial concentration.
- Identify regions requiring margin review.
- Visualize supplied factory coordinates.
- Compare country-level financial performance.

## Metrics

Factory Revenue:
Total sales of products assigned to a factory.

Factory Gross Profit:
Total gross profit of products assigned to a factory.

Geographical Revenue Contribution:
Location revenue divided by selected portfolio revenue.

Margin Gap:
Location gross margin minus selected portfolio gross margin.

Contribution Gap:
Profit contribution minus revenue contribution.

Revenue HHI:
Sum of squared revenue contribution percentages.

Effective Location Count:
10000 divided by revenue HHI.

## Analytical Policies

- A 20 percent revenue contribution triggers a dependency flag.
- This is an exploratory threshold, not an industry benchmark.
- The threshold can be changed during interactive analysis.
- Geographical concentration measures financial dependency.
- It does not establish traffic congestion or shipping delays.
- Factory performance uses the supplied product-factory mapping.
- Factory operating expenses are not independently measured.
- Customer locations and factory locations are distinct concepts.
- Missing factory coordinates do not remove financial records.
- State and province groups include country identifiers.
- Original division classifications remain unchanged.
- Financial periods use Order Date.
- Currency remains unspecified.
- Factory map rendering will be browser-tested during dashboard QA.
- Map background assets may require internet connectivity.

## Outputs

- Five analytical CSV tables.
- Seven interactive HTML charts.
- Interactive factory location map included.
- Geographical summary JSON.
- Automated testing XML report.

## Reproduction

python -m scripts.run_geography

## Testing

python -m pytest tests/test_geography.py -v
