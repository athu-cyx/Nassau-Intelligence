# Nassau Intelligence - Dashboard Architecture

Institution: Unified Mentor

## Application

Streamlit financial analytics platform.

## Current Functional Page

Executive Overview

- Actual financial KPI cards
- Revenue and gross profit metrics
- Margin and cost analysis
- Product and division charts
- Product financial snapshot
- Filtered CSV download

## Global Filters

- Order date range
- Division
- Product name or product ID search
- Margin threshold
- Reset filters

The default margin threshold is 65 percent.
It is an exploratory user-adjustable target,
not an industry benchmark.

The threshold flags products without removing records.

## Architecture

- app.py: Application entry point
- src/config.py: Application configuration
- src/ui/filters.py: Shared filtering logic
- src/ui/navigation.py: Sidebar navigation
- src/ui/components.py: Reusable dashboard components
- src/ui/layout.py: Shared application layout
- src/views/overview.py: Executive Overview

## Remaining Development

Seven additional pages will be connected in Step 15.
Premium styling and animations will be implemented in Step 16.
Browser and mobile testing will be completed in Step 17.

Automated AppTest tests do not replace visual browser testing.

## Run

python -m streamlit run app.py

## Testing

python -m pytest tests/test_dashboard.py -v