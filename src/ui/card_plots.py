"""Small charts based only on the current filter selection."""
from html import escape
import math
import pandas as pd
from src.analytics.priority import POLICY


def _pareto(series, threshold):
    values = series[series > 0].sort_values(ascending=False)
    if values.empty:
        return [None] * 4
    shares = values / values.sum() * 100
    hhi = (shares ** 2).sum()
    return [int((shares.cumsum() < threshold - 1e-9).sum()) + 1,
            shares.head(5).sum(), hhi, 10000 / hhi]


def series_for(df, page, target=65):
    """Each point uses its month's active items. Trend summaries expand to date."""
    months = df["Order Date"].dt.to_period("M").rename("month")
    grouped = df.groupby(months, observed=True)
    totals = grouped[["Sales", "Gross Profit", "Cost"]].sum()
    gm = 100 * totals["Gross Profit"] / totals.Sales
    if page == "trends":
        return pd.DataFrame(dict(n=range(1, len(gm)+1), sigma=gm.expanding(2).std(ddof=0),
                                 high=gm.cummax(), low=gm.cummin()), index=gm.index)
    if page == "geography_view":
        return pd.DataFrame(dict(
            factories=grouped.Factory.nunique(), regions=grouped.Region.nunique(),
            states=df.assign(month=months).drop_duplicates(
                ["month", "Country/Region", "State/Province"]).groupby("month").size(),
            countries=grouped["Country/Region"].nunique()))
    keys = ["Division"] if page == "division_view" else ["Product ID", "Product Name", "Division"]
    by = df.groupby([months, *keys], observed=True)[["Sales", "Gross Profit", "Cost"]].sum()
    rows = []
    for month, group in by.groupby(level=0):
        sales, profit = group.Sales, group["Gross Profit"]
        margin = 100 * profit / sales
        risk = margin < target - 1e-8
        high = profit >= profit.median()
        if page == "products":
            row = [len(group), profit.sum(), (high & ~risk).sum(), risk.sum()]
        elif page == "overview":
            units = grouped.get_group(month).Units
            count = units.sum() if not units.isna().any() else None
            row = [count, profit.sum()/count if count else None, len(group),
                   gm.loc[:month].std(ddof=0) if month != gm.index[0] else None, risk.sum()]
        elif page == "division_view":
            row = [len(group), gm[month], margin.max(), (margin < gm[month] - 1e-8).sum()]
        elif page == "diagnostics":
            ratio = 100 * group.Cost.sum() / sales.sum()
            heavy = 100 * group.Cost / sales > ratio + 1e-8
            low = (sales < sales.median()) & ~high
            action = risk & ((profit < 0) | (target - margin > POLICY.tolerance + 1e-8))
            row = [ratio, heavy.sum(), risk.sum(), action.sum(),
                   (sales * target / 100 - profit).clip(lower=0).sum(),
                   (heavy & risk).sum(), (low & risk).sum()]
        elif page == "concentration":
            a, b = _pareto(sales, target), _pareto(profit, target)
            row = [v for pair in zip(a, b) for v in pair]
        else:
            raise ValueError(f"Unknown card family {page}")
        rows.append(row)
    return pd.DataFrame(rows, index=totals.index)


def line(values, caption, index):
    valid = [(m, float(v)) for m, v in values.items() if pd.notna(v) and math.isfinite(v)]
    if not valid:
        return '<small class="ni-mini-note">Insufficient history</small>'
    lo, hi = min(v for m,v in valid), max(v for m,v in valid)
    start, end = values.index[0].ordinal, values.index[-1].ordinal
    last = None
    path, dots = [], []
    for m, v in valid:
        x = 100 if start == end else 4 + 192 * (m.ordinal-start)/(end-start)
        y = 17 if lo == hi else 30 - 26*(v-lo)/(hi-lo)
        path.append(('L' if last == m.ordinal - 1 else 'M') + f'{x:.2f},{y:.2f}')
        dots.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.8"><title>{m} · {v:,.2f}</title></circle>')
        last = m.ordinal
    note = caption if len(valid)>1 else 'Single observation'
    desc = escape(f'{note} · {valid[0][0]} to {valid[-1][0]} · {lo:,.2f} to {hi:,.2f}')
    return (f'<div class="ni-mini ni-ink-{index%4}"><svg role="img" aria-label="{desc}" '
            f'viewBox="0 0 200 34" preserveAspectRatio="none"><title>{desc}</title>'
            f'<path d="{" ".join(path)}" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linejoin="round"/>{"".join(dots)}</svg>'
            f'<small>{note} · {valid[-1][0].strftime("%b %y")}</small></div>')


def card_plots(df, page, target=65):
    table = series_for(df, page, target)
    plots = []
    for i, (_, values) in enumerate(table.items()):
        expanding = page == "trends" or (page == "overview" and i == 3)
        plots.append(line(values, "To date" if expanding else "Monthly", i))
    return plots


def action_plots(recommendations):
    """Action counts describe the selected period, not a time series."""
    p = recommendations.Priority
    counts = [p.isin(["Critical", "High"]).sum(), p.eq("Medium").sum(), p.eq("Monitor").sum()]
    n = len(p)
    plots = []
    for i in range(4):
        pieces = []
        x = 0
        for j, v in enumerate(counts):
            w = 200 * v / max(n, 1)
            if i == 0 or i == j + 1:
                pieces.append(f'<rect class="ni-ink-{[3,2,0][j]}" x="{x:.3f}" y="10" width="{w:.3f}" height="12"/>')
                x += w
        label = "Priority mix" if not i else f"{counts[i-1]} of {n} actions"
        desc = f"High or critical {counts[0]}, medium {counts[1]}, monitor {counts[2]}" if not i else label
        plots.append(f'<div class="ni-mini ni-action"><svg role="img" aria-label="{desc}" viewBox="0 0 200 34" '
                     f'preserveAspectRatio="none"><title>{desc}</title><rect x="0" y="10" width="200" '
                     f'height="12" fill="currentColor" opacity=".15"/>{"".join(pieces)}</svg>'
                     f'<small>{label}</small></div>')
    return plots
