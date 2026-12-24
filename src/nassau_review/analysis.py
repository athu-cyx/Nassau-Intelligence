"""Financial controls and descriptive, year-forward product screening."""
from src.analytics.priority import decision, ORDER
import math
import pandas as pd

EPS = 1e-8


class FinancialDataError(ValueError):
    """Input fails a financial or identifier invariant."""


def checked(frame):
    required = ["Row ID", "Order Date", "Product ID", "Product Name",
                "Division", "Sales", "Gross Profit", "Cost", "Units"]
    missing = sorted(set(required) - set(frame))
    if missing or frame.empty or not frame.columns.is_unique:
        raise FinancialDataError(f"Check empty data, repeated columns or missing fields {missing}")
    d = frame[required].copy()
    for col in ["Row ID", "Product ID", "Product Name", "Division"]:
        d[col] = d[col].astype("string").str.strip()
        if d[col].fillna("").eq("").any():
            raise FinancialDataError(f"Blank {col}")
    if d["Row ID"].duplicated().any():
        raise FinancialDataError("Duplicate Row ID")
    if (d.groupby("Product ID")[["Product Name", "Division"]].nunique() > 1).any().any():
        raise FinancialDataError("Conflicting name or division for one Product ID")
    date = d["Order Date"]
    if not pd.api.types.is_datetime64_any_dtype(date):
        date = pd.to_datetime(date, format="%d-%m-%Y", errors="coerce").fillna(
            pd.to_datetime(date, format="%Y-%m-%d", errors="coerce"))
    if date.isna().any():
        raise FinancialDataError("Invalid Order Date")
    d["Year"] = date.dt.year
    for col in ["Sales", "Gross Profit", "Cost", "Units"]:
        raw = d[col]
        v = pd.to_numeric(raw, errors="coerce").astype(float)
        valid = v.abs().lt(float("inf"))
        if col == "Units":
            valid &= v.gt(0) & v.mod(1).eq(0)
            valid |= raw.isna()
        if not valid.all():
            raise FinancialDataError(f"Invalid {col} on {int((~valid).sum())} rows")
        d[col] = v
    if (d.Sales <= 0).any() or (d.Cost < 0).any():
        raise FinancialDataError("Expected positive sales and nonnegative cost")
    diff = d.Sales - d.Cost - d["Gross Profit"]
    if diff.abs().gt(0.005000001).any():
        raise FinancialDataError("Sales less cost differs from gross profit by over half a cent")
    return d


def products(d, target):
    if not math.isfinite(target) or not 0 <= target <= 100:
        raise ValueError("Margin target must be 0 to 100 percent")
    p = d.groupby("Product ID").agg(
        Product=("Product Name", "first"), Lines=("Sales", "size"),
        Revenue=("Sales", "sum"), Profit=("Gross Profit", "sum"),
        Cost=("Cost", "sum"))
    p["Margin %"] = 100 * p.Profit / p.Revenue
    p["Review"] = p["Margin %"] < target - EPS
    p["Gap"] = (target * p.Revenue / 100 - p.Profit).clip(lower=0).where(p.Review, 0)
    p["Priority"], p["Score"] = zip(*(decision(r.Revenue, r.Profit, r.Lines, target)
                                        for r in p.itertuples()))
    p["Evidence"] = p.Lines.lt(10).map({True: "Sparse", False: "10+ lines"})
    p["Action"] = "Maintain and monitor"
    p.loc[p.Review, "Action"] = "Test price or terms"
    p.loc[p.Priority.eq("High"), "Action"] = "Review sourcing and price"
    p.loc[p.Profit < 0, "Action"] = "Check loss and cost allocation"
    p.loc[p.Review & p.Profit.ge(0) & p.Lines.lt(10), "Action"] = "Verify sparse sample first"
    p.loc[p.Review & p.Priority.eq("Monitor"), "Action"] = "Within tolerance. Check next close."
    return (p.assign(_order=p.Priority.map(ORDER))
            .sort_values(["_order", "Score", "Gap", "Product"], ascending=[True, False, False, True])
            .drop(columns="_order"))


def persistence(d, target):
    years = sorted(d.Year.unique())
    if len(years) < 2 or years[-1] - years[-2] != 1:
        return None
    a, b = [products(d[d.Year == y], target).Review for y in years[-2:]]
    keys = a.index.intersection(b.index)
    x, y = a.loc[keys], b.loc[keys]
    tp, fp, fn, tn = [int(z.sum()) for z in (x & y, x & ~y, ~x & y, ~x & ~y)]

    def pct(n, total):
        return 100 * n / total if total else None

    return {"From": int(years[-2]), "To": int(years[-1]), "Shared": len(keys),
            "Later only": len(b)-len(keys), "Earlier only": len(a)-len(keys),
            "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "Precision": pct(tp, tp+fp), "Recall": pct(tp, tp+fn),
            "Always review precision": pct(tp+fn, len(keys))}


def sensitivity(d, target):
    rows = []
    for t in sorted({max(0, target-5), target, min(100, target+5)}):
        p = products(d, t)
        rows.append({"Target %": t, "Below target": int(p.Review.sum()),
                     "Revenue under review": p.loc[p.Review, "Revenue"].sum(),
                     "Total gap": p.Gap.sum()})
    return pd.DataFrame(rows)
