"""Repair pre-R1 imports retained by a warm Streamlit worker."""
from importlib import invalidate_caches, reload
from inspect import signature
import sys
from threading import RLock

BUILD = "NI-R2"
_lock = RLock()

# Dependencies before their consumers. Never reload Streamlit or other libraries.
_ORDER = """
analytics.priority analytics.profitability analytics.cost_analysis analytics.scenarios
analytics.brief analytics.recommendations nassau_review.analysis
ui.filters ui.components ui.analytics_panels ui.brief ui.detail ui.scenario_panels
ui.navigation visualization.eda_charts visualization.diagnostic_charts
visualization.division_charts visualization.geography_charts visualization.pareto_charts
visualization.product_charts visualization.volatility_charts visualization.summary
nassau_review.panel views.overview views.products views.division_view views.diagnostics
views.concentration views.trends views.geography_view views.strategy
""".split()


def _outdated():
    for name, feature in (
        ("analytics.priority", "assess"),
        ("ui.navigation", "NAV_BUILD"),
        ("ui.brief", "offer_pdf"),
        ("ui.scenario_panels", "opportunity_panel"),
        ("visualization.geography_charts", "offline_factory_map"),
        ("views.overview", "OVERVIEW_BUILD"),
        ("ui.components", "CHART_BUILD"),
    ):
        module = sys.modules.get("src." + name)
        if module is not None and (not hasattr(module, feature) or
                                   (feature.endswith("_BUILD") and getattr(module, feature) != BUILD)):
            return True
    products = sys.modules.get("src.views.products")
    if products is not None:
        render = getattr(products, "render_products", None)
        return render is None or "full" not in signature(render).parameters
    return False


def synchronize():
    """Normal reruns only check contracts. Cold starts keep lazy imports."""
    with _lock:
        if not _outdated():
            return
        invalidate_caches()
        for name in _ORDER:
            module = sys.modules.get("src." + name)
            if module is not None:
                reload(module)
        if _outdated():
            raise ImportError("Incomplete dashboard release. Reboot after deployment.")
