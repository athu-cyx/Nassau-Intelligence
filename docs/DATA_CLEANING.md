# Nassau Intelligence — Data Cleaning Policy

## Original Dataset

Nassau Candy Distributor.csv is preserved without modification.

## Financial Rules

- Positive sales values are required.
- Manufacturing cost must be non-negative.
- Sales minus cost must reconcile with gross profit.
- Valid negative gross profit records are retained.
- Invalid records are exported separately.
- Missing quantities are not fabricated.

## Date Rules

- Original dates use DD-MM-YYYY.
- Processed dates use YYYY-MM-DD.
- Financial analysis uses Order Date.
- Shipping durations greater than 30 days are review flags.
- Suspicious shipping dates are preserved, not corrected without evidence.

## Product and Factory Mapping

- Product IDs remain unchanged.
- Product names and division labels are standardized.
- Factory information comes from the supplied project description.
- Fizzy Lifting Drinks remains classified as Sugar in the original dataset.
- The reference division Other is retained separately for comparison.

## Financial Limitations

- Currency has not been explicitly confirmed.
- Gross profit is not equivalent to net profit.
- Additional operational expenses are not available.
- Shipping anomalies prevent reliable delivery-efficiency conclusions.
- Factory financial metrics represent mapped product activity,
  not independently measured factory operating expenses.

## Output Files

- data/processed/cleaned_orders.csv
- data/processed/rejected_orders.csv
- reports/testing/data_quality.json
- data/reference/factories.csv
- data/reference/product_factory_mapping.csv
