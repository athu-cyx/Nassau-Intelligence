"""Deterministic gross-profit scenarios. Percent inputs use percentage units."""
import math
import pandas as pd


def _bounded(value, low, high):
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"Value outside [{low}, {high}]")
    return float(value)


def simulate(sales, cost, price=0, unit_cost=0, volume=0):
    """Hold product mix fixed and scale variable cost with volume."""
    if not all(map(math.isfinite, (sales, cost))) or sales <= 0 or cost < 0:
        raise ValueError("Expected positive sales and nonnegative cost")
    p = _bounded(price, -50, 50) / 100
    c = _bounded(unit_cost, -50, 50) / 100
    v = _bounded(volume, -100, 100) / 100
    base = sales - cost
    revised = sales * (1+p) - cost * (1+c)
    new_sales = sales * (1+p) * (1+v)
    new_cost = cost * (1+c) * (1+v)
    gp = new_sales - new_cost
    # Match baseline gross profit. A positive contribution is required.
    parity = 100 * (base/revised - 1) if base > 0 and revised > 0 else None
    return {
        "Price change %": price, "Unit cost change %": unit_cost,
        "Volume change %": volume, "Revenue": new_sales, "Cost": new_cost,
        "Gross profit": gp, "Margin %": 100*gp/new_sales if new_sales else None,
        "GP change": gp-base, "Volume change for GP parity %": parity,
        "Price effect": sales*p, "Cost effect": -cost*c, "Volume effect": revised*v,
    }


def exposure(profit, drop):
    """Apply one volume shock to nested sets of positive contributors."""
    rate = _bounded(drop, 0, 100)/100
    values = profit["Gross_Profit"]
    if not values.map(math.isfinite).all():
        raise ValueError("Non-finite profit")
    ranked = profit.loc[values.gt(0)].sort_values(
        ["Gross_Profit", "Product ID"], ascending=[False, True])
    n = len(ranked)
    if not n:
        return pd.DataFrame()
    total = float(values.sum())
    rows = []
    for k in sorted({1, min(3, n), min(5, n)}):
        group = ranked.head(k)
        loss = float(group["Gross_Profit"].sum()) * rate
        rows.append({"Top products": k, "Volume decline %": drop,
                     "GP at risk": loss, "Remaining GP": total-loss,
                     "GP decline %": 100*loss/total if total > 0 else None,
                     "Products affected": ", ".join(group["Product Name"].astype(str))})
    return pd.DataFrame(rows)


def bridge(monthly):
    """Compare common observed calendar months across the latest two years."""
    data = monthly[["Period", "Revenue", "Gross_Profit"]].copy()
    if data.empty:
        return None
    dates = pd.to_datetime(data["Period"], format="%Y-%m", errors="raise")
    if dates.isna().any() or dates.duplicated().any():
        raise ValueError("Expected one observation per month")
    data.index = dates.dt.month
    years = sorted(dates.dt.year.unique())
    if len(years) < 2 or years[-1] != years[-2]+1:
        return None
    a, b = [data.loc[dates.dt.year.to_numpy() == year] for year in years[-2:]]
    months = sorted(a.index.intersection(b.index))
    if not months:
        return None
    (s0, g0), (s1, g1) = [
        tuple(frame.loc[months, ["Revenue", "Gross_Profit"]].sum())
        for frame in (a, b)]
    if min(s0, s1) <= 0:
        raise ValueError("Positive revenue required")
    m0, m1 = g0/s0, g1/s1
    return {"From": int(years[-2]), "To": int(years[-1]),
            "Months": ", ".join(f"{m:02d}" for m in months),
            "Opening GP": g0, "Revenue effect": (s1-s0)*m0,
            "Margin effect": s1*(m1-m0), "Closing GP": g1,
            "GP change": g1-g0, "Revenue growth %": 100*(s1/s0-1),
            "GP growth %": 100*(g1/g0-1) if g0 > 0 else None,
            "Margin change pp": (m1-m0)*100}


def targets(result, baseline_margin, units, target):
    """Alternative target paths under projected unit economics."""
    target = _bounded(target, 0, 100)
    sales, cost = result["Revenue"], result["Cost"]
    if not all(math.isfinite(x) and x >= 0 for x in (sales,cost)):
        raise ValueError("Check scenario revenue and manufacturing cost")
    qty = (units*(1+result["Volume change %"]/100)
           if pd.notna(units) and math.isfinite(units) and units > 0 else None)
    if not sales or qty == 0:
        return {"Margin change pp":None, "Target unit price":None,
                "Cost reduction needed":None, "Projected units":qty}
    return {"Margin change pp":result["Margin %"]-baseline_margin,
            "Target unit price":cost/qty/(1-target/100) if qty and target < 100 else None,
            "Cost reduction needed":max(0.,cost-sales*(1-target/100)),
            "Projected units":qty}
