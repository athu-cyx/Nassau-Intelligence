from src.views.overview import render_overview
from src.views.products import render_products
from src.views.division_view import render_divisions
from src.views.diagnostics import render_diagnostics
from src.views.concentration import render_concentration
from src.views.trends import render_trends
from src.views.geography_view import render_geography
from src.views.strategy import render_strategy


PAGE_RENDERERS = {
    "Executive Overview":
        render_overview,

    "Product Profitability":
        render_products,

    "Division Performance":
        render_divisions,

    "Cost & Margin Diagnostics":
        render_diagnostics,

    "Profit Concentration":
        render_concentration,

    "Margin Trends & Volatility":
        render_trends,

    "Factory & Regional Insights":
        render_geography,

    "Strategic Recommendations":
        render_strategy,
}