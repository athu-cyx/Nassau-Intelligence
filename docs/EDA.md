# Nassau Intelligence

## Exploratory Data Analysis

Institution: Unified Mentor

### Objectives

- Understand the financial dataset.
- Explore sales, cost, profit and unit distributions.
- Compare products, divisions, factories and regions.
- Identify monthly and yearly financial trends.
- Examine financial correlations.
- Identify potential statistical outliers.
- Generate reproducible analytical tables and visualizations.

### Statistical Methods

- Count
- Mean
- Median
- Standard deviation
- Variance
- Minimum and maximum
- Quartiles
- Interquartile range
- Skewness
- Pearson correlation
- Weighted gross margin
- Revenue and profit contribution
- Population standard deviation of monthly margins

### Generated Tables

1. Descriptive statistics
2. Product summary
3. Division summary
4. Regional summary
5. State summary
6. Factory summary
7. Monthly summary
8. Yearly summary
9. Correlation matrix
10. Outlier summary
11. Missing values

### Generated Interactive Charts

1. Monthly financial performance
2. Monthly gross margin trend
3. Product revenue distribution
4. Division revenue versus gross profit
5. Order-line sales distribution
6. Manufacturing cost versus sales
7. Financial correlation matrix
8. Regional financial performance

### Interpretation Rules

- Statistical outliers are not automatically invalid records.
- Correlation does not establish causation.
- Gross profit must not be described as net profit.
- Overall margins use revenue-weighted financial calculations.
- Currency remains unspecified until confirmed.
- Shipping date anomalies are preserved.
- Financial time trends use Order Date.
- Factory metrics represent mapped product activity.
- Small product sample sizes require cautious interpretation.
- Distinct Order IDs are not assumed to represent customer baskets.

### Research Paper Integration

All analytical tables are generated from the actual dataset.
The interactive charts are available as standalone HTML files.
Publication-ready static figures will be prepared during reporting.

### Reproduction

Run from the project root:

python -m scripts.run_eda

### Testing

python -m pytest tests/test_eda.py -v
