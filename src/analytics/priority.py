"""Shared, configurable screening policy. Scores are not probabilities."""
from dataclasses import dataclass
import math
import pandas as pd

ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Monitor": 3}


@dataclass(frozen=True)
class Policy:
    tolerance: float = .25
    high: float = 60
    half_gap: float = 250
    severe: float = 20
    lines: int = 50
    # gap, severity, sample, coverage, revenue share, positive profit share, strategic
    weights: tuple = (70, 12, 6, 4, 4, 2, 2)
    strategic_ids: tuple = ()

    def __post_init__(self):
        if (len(self.weights) != 7 or min(self.weights) < 0 or sum(self.weights) != 100
                or min(self.half_gap, self.severe, self.lines) <= 0
                or not 0 <= self.tolerance < self.severe or not 0 <= self.high <= 100):
            raise ValueError("Invalid review policy")


POLICY = Policy()
TOLERANCE_PP = POLICY.tolerance


def decision(sales, profit, lines, target, coverage=1, revenue_share=0,
             profit_share=0, strategic=False, policy=POLICY):
    if (not all(math.isfinite(x) for x in [sales,profit,lines,target,coverage,revenue_share,profit_share])
            or sales <= 0 or lines < 0 or not 0 <= target <= 100):
        raise ValueError("Check financial values and target")
    delta = target - profit * 100 / sales
    gap = max(0., target * sales / 100 - profit)
    if profit >= 0 and delta <= policy.tolerance + 1e-8:
        return "Monitor", 0.
    factors = (gap/(gap+policy.half_gap), delta/policy.severe, lines/policy.lines,
               coverage, revenue_share, profit_share, int(strategic))
    score = round(sum(w*min(1,max(0,v)) for w,v in zip(policy.weights,factors)),2)
    return ("Critical" if profit < 0 else "High" if score >= policy.high else "Medium"), score


def assess(p, target, policy=POLICY):
    """Apply one ranking to either independent control totals or dashboard aggregates."""
    p = p.copy()
    if p.empty:
        return p
    positive = p.Gross_Profit.clip(lower=0).sum()
    sales = p.Revenue.sum()
    results = []
    for _, row in p.iterrows():
        lines = int(row.get("Records",0))
        coverage = row.get("Known_Unit_Records",lines)/max(lines,1)
        share = max(0,row.Gross_Profit)/positive if positive else 0
        strategic = row.get("Product ID", "") in policy.strategic_ids
        kind, score = decision(row.Revenue,row.Gross_Profit,lines,target,coverage,
                               row.Revenue/sales,share,strategic,policy)
        delta = target-100*row.Gross_Profit/row.Revenue
        level = ("Loss" if row.Gross_Profit < 0 else "Severe" if delta >= policy.severe-1e-8
                 else "Below" if delta > 1e-8 else "On target")
        if kind == "Critical":
            action = "Investigate losses by reconciling invoice prices and unit costs before accepting new orders."
        elif kind == "Monitor":
            action = ("Within tolerance. Check the next monthly close before changing prices."
                      if delta > 1e-8 else "Protect margin and monitor demand.")
        elif lines < 10 or coverage < 1:
            action = "Verify invoices and unit counts before testing a price change."
        elif kind == "High" or target == 100:
            action = "Request two supplier quotes and compare the saving against the gap."
        elif row.get("Low Sales Low Profit",False):
            action = "Check repeat demand and test a smaller assortment with replacement sales tracked."
        else:
            action = "Pilot a smaller discount on matched orders and track gross profit and volume."
        results.append((kind,score,level,action,strategic,100*share))
    p[["Priority","Score","Margin severity","Recommended Action","Strategic","Positive GP share %"]] = (
        pd.DataFrame(results,index=p.index))
    return p


def policy_note():
    p = POLICY
    return (f"Losses are Critical. Monitor other gaps up to {p.tolerance:g} pp. High starts at "
            f"{p.high:g} points. Other actionable gaps are Medium. Weights {p.weights} cover "
            f"gap / (gap + {p.half_gap:g}), shortfall capped at {p.severe:g} pp, lines capped "
            f"at {p.lines}, unit completeness, revenue share, positive profit share and strategic "
            "designation. Coverage describes available evidence, not statistical confidence.")
