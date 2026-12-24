"""Financial comparisons and review decisions for the selected portfolio."""
from dataclasses import replace
import pandas as pd
from src.analytics.pareto import build_pareto_table
from src.analytics.scenarios import bridge

from src.analytics.priority import decision, ORDER


def comparisons(full, filters):
    from src.ui.filters import apply_filters

    end = pd.Timestamp(filters.end_date)
    start = max(pd.Timestamp(filters.start_date), pd.Timestamp(end.year, 1, 1))
    # Match the same visible calendar window in the preceding year.
    windows = []
    for offset in (1, 0):
        a, b = [v - pd.DateOffset(years=offset) for v in (start, end)]
        part = apply_filters(full, replace(filters, start_date=a.date(), end_date=b.date()))
        monthly = part.groupby(part["Order Date"].dt.strftime("%Y-%m")).agg(
            Revenue=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"),
            Cost=("Cost", "sum"))
        monthly.index.name = "Period"
        windows.append(monthly.reset_index())
    result = bridge(pd.concat(windows, ignore_index=True))
    if not result:
        return {}, "YoY unavailable for this selection. No matching prior-year months."
    months = result["Months"].split(", ")
    cost0, cost1 = [w.loc[w.Period.str[-2:].isin(months), "Cost"].sum() for w in windows]
    deltas = {
        "Total Revenue": result["Revenue growth %"],
        "Gross Profit": result["GP growth %"],
        "Gross Margin": result["Margin change pp"],
        "Manufacturing Cost": 100*(cost1/cost0-1) if cost0 > 0 else None,
    }
    interval = f'{start:%d %b} – {end:%d %b}'
    selected = "all 12 months" if len(months) == 12 else "months " + ", ".join(months)
    note = (f"Totals cover the full selection. YoY compares {interval} in "
            f"{end.year} vs {end.year-1}, matching {selected}. "
            "Partial months can affect comparisons.")
    return deltas, note


def findings(p, target):
    total = p.Revenue.sum()
    margin = 100*p.Gross_Profit.sum()/total
    diff = margin - target
    below = p["Gross Margin (%)"] < target-1e-8
    gap = (p.Revenue*target/100 - p.Gross_Profit).clip(lower=0).where(below, 0)
    ranked = build_pareto_table(p, "Gross_Profit")
    core = ranked[ranked["Core Contributor"]]
    share = core["Individual Contribution (%)"].sum()
    weakest = p.loc[p["Gross Margin (%)"].idxmin()]
    choices = []
    for i, row in p.loc[below].iterrows():
        kind, score = decision(row.Revenue, row.Gross_Profit, row.get("Records", 0), target)
        choices.append((ORDER[kind], -score, -gap.loc[i], row["Product Name"], kind))
    action = "All products meet the target."
    if choices:
        _, _, amount, name, kind = min(choices)
        if kind == "Monitor":
            action = f"Monitor {name} at the next close. All shortfalls are within tolerance."
        elif kind == "Critical":
            action = f"Check the loss on {name} first."
        else:
            action = f"Start with {name} ({-amount:,.2f})."
    position = (f"{abs(diff):.2f} pp {'above' if diff>0 else 'below'}"
                if abs(diff) >= 0.005 else "within 0.005 pp of")
    return [
        ("Portfolio margin", f"{margin:.2f}% is {position} the {target:g}% target."),
        ("Below target", f"{int(below.sum())} of {len(p)} products fall short."),
        ("Profit concentration", f"{len(core)} of {len(p)} products contribute {share:.2f}% "
         "of positive gross profit." if len(core) else "No positive product profit in this selection."),
        ("Lowest margin", f"{weakest['Product Name']} at {weakest['Gross Margin (%)']:.2f}%."),
        ("Cost reduction scenario", f"Closing individual gaps at unchanged sales would require "
         f"{gap.sum():,.2f} in cost reductions. {action}")
    ]


def intervention(row, target):
    sales, profit = float(row["Revenue"]), float(row["Gross_Profit"])
    cost = sales - profit
    gap = max(0., sales*target/100 - profit)
    delta = target - profit/sales*100
    sparse = bool(row["Small Sample Flag"])
    lines = int(row.get("Records", 0))
    evidence = "Limited" if sparse else "Moderate" if lines < 50 else "Stronger"
    priority, score = decision(sales, profit, lines, target)
    increase = (f"{100*gap/((1-target/100)*sales):,.2f}%"
                if target < 100 else "unattainable at positive cost")
    detail = (f"Margin {100*profit/sales:.2f}% vs {target:g}% ({delta:.2f} pp short). "
              f"Gross profit gap {gap:,.2f}. Reduce cost by {gap:,.2f} "
              f"({100*gap/cost:.2f}%) or raise unit price by {increase}. "
              f"{evidence} evidence from {lines:,} lines. Review score {score:.2f}/100.")
    if profit < 0:
        action = "Reconcile invoices and unit costs before accepting another loss-making order."
    elif priority == "Monitor":
        action = "Within tolerance. Check the next monthly close before changing prices."
    elif sparse:
        action = "Verify individual invoices and gather more orders before a pilot."
    elif priority == "High" or target == 100:
        action = "Request two supplier quotes and compare the saving against the gap."
    elif row["Portfolio Review Flag"]:
        action = "Check repeat demand and test a smaller assortment with replacement sales tracked."
    else:
        action = "Pilot a smaller discount on matched orders and track gross profit and volume."
    return priority, detail, action


def outlook(monthly, start, end):
    """One-step rolling baseline with an empirical absolute-error band."""
    import math
    frame = monthly.set_index(pd.PeriodIndex(monthly["Period"], freq="M")).sort_index()
    first, last = pd.Timestamp(start), pd.Timestamp(end)
    first = first.to_period("M") + int(not first.is_month_start)
    if not last.is_month_end:
        return None
    last = last.to_period("M")
    frame = frame.loc[first:last]
    if len(frame) < 15 or not frame.index.equals(pd.period_range(first, last, freq="M")):
        return None
    rows = []
    for field in ("Revenue", "Gross_Profit"):
        x = frame[field].astype(float)
        if not x.map(math.isfinite).all():
            return None
        mean = x.rolling(3).mean()
        errors = (x - mean.shift(1)).abs().dropna()
        # Finite-sample rank on past errors. Serial dependence limits calibration.
        radius = sorted(errors)[math.ceil(.8*(len(errors)+1))-1]
        point = mean.iloc[-1]
        lower = point-radius
        rows.append({"Metric": field.replace("_"," "), "Estimate": point,
                     "Lower": max(0,lower) if field=="Revenue" else lower,
                     "Upper": point+radius, "Mean absolute error": errors.mean()})
    return str(last+1), len(errors), pd.DataFrame(rows)
