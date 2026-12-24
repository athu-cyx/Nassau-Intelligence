from importlib import import_module


def _page(module, name):
    def render(*args, **kwargs):
        return getattr(import_module("src.views." + module), name)(*args, **kwargs)
    return render


PAGE_RENDERERS = {
    "Executive Overview":
        _page("overview", "render_overview"),

    "Product Profitability":
        _page("products", "render_products"),

    "Division Performance":
        _page("division_view", "render_divisions"),

    "Cost & Margin Diagnostics":
        _page("diagnostics", "render_diagnostics"),

    "Profit Concentration":
        _page("concentration", "render_concentration"),

    "Margin Trends & Volatility":
        _page("trends", "render_trends"),

    "Factory & Regional Insights":
        _page("geography_view", "render_geography"),

    "Strategic Recommendations":
        _page("strategy", "render_strategy"),
}