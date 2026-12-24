"""Interactive decision support for the current global filter selection."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analytics.scenarios import bridge, exposure, simulate
from src.ui.analytics_panels import export_table, metric_grid
from src.ui.components import render_chart


def _waterfall(title, names, values, key):
    fig = go.Figure(go.Waterfall(
        measure=["absolute"] + ["relative"]*(len(values)-2) + ["total"],
        x=names, y=list(values[:-1])+[0],
        text=[f"{v:,.2f}" for v in values], textposition="none",
        hovertemplate="%{x}  %{text}<extra></extra>",
        connector={"line": {"color": "#71717A"}},
        increasing={"marker": {"color": "#52D3AE"}},
        decreasing={"marker": {"color": "#FB818A"}},
        totals={"marker": {"color": "#8CAEFF"}}, cliponaxis=False))
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=names)
    fig.update_layout(title=title, height=355, margin=dict(t=72, b=38, l=18, r=24),
                      showlegend=False)
    render_chart(fig, key)
    st.caption("  ·  ".join(f"{n} {v:,.2f}" for n,v in zip(names,values)))


def price_panel(products, target):
    if products.empty:
        return
    with st.container(border=True):
        st.subheader("Price, cost and volume simulator")
        st.caption("Test one product against its current gross profit. "
                   "Inputs are relative changes. All manufacturing cost varies with volume. "
                   "Fixed expenses, substitution and changes in sales mix are excluded.")
        view = products.sort_values(["Required Cost Reduction", "Product ID"],
                                    ascending=[False, True]).reset_index(drop=True)
        choices = (view["Product Name"].astype(str)+" · "+view["Product ID"].astype(str)).tolist()
        choice = st.selectbox("Product to test", choices, key="scenario_sku")
        row = view.iloc[choices.index(choice)]
        if row["Small Sample Flag"]:
            st.warning("Fewer than ten lines support this estimate. Validate demand before acting.")
        a, b, c = st.columns(3)
        p = a.slider("Price change (%)", -50, 50, 0, key="scenario_price")
        u = b.slider("Unit cost change (%)", -50, 50, 0, key="scenario_cost")
        v = c.slider("Volume change (%)", -100, 100, 0, key="scenario_volume")
        sales, cost = float(row["Revenue"]), float(row["Total_Cost"])
        target = st.slider("Scenario target (%)", 0., 100., float(target), .5,
                           key=f"simulation_target_{target}")
        st.caption("Hypothetical scenario. This local target affects only the simulator.")
        from src.analytics.scenarios import targets
        import math
        if not math.isfinite(cost) or cost < 0 or not math.isfinite(sales) or sales <= 0:
            st.warning("Check baseline revenue and cost before modelling this product.")
            return
        result = simulate(sales, cost, p, u, v)
        units = row.get("Units") if not row.get("Missing Unit Records",0) else None
        base = simulate(sales,cost)
        for item in (base,result):
            item.update(targets(item,base["Margin %"],units,target))
        metric_grid([("Scenario gross profit", result["Gross profit"], 2, ""),
                     ("Change in gross profit", result["GP change"], 2, ""),
                     ("Scenario margin", result["Margin %"], 2, "%")], "ni_scenario")
        def show(value, suffix=""):
            return "Unavailable" if value is None else f"{value:,.2f}{suffix}"
        st.write(f"Revenue **{show(result['Revenue'])}** · Cost **{show(result['Cost'])}** · "
                 f"Margin change **{show(result['Margin change pp'], ' pp')}**")
        st.write(f"Target price per unit **{show(result['Target unit price'])}** · "
                 f"Alternative cost cut **{show(result['Cost reduction needed'])}**")
        st.caption("At projected volume, divide projected unit cost by one minus the target fraction. "
                   "Unit price requires complete units, positive volume and a target below 100%. "
                   "A cost cut assumes fixed projected sales. Do not combine both paths.")
        parity = result["Volume change for GP parity %"]
        if parity is not None:
            st.write(f"To preserve current gross profit, volume must reach at least "
                     f"{100+parity:,.2f}% of current volume under these price and cost assumptions.")
        else:
            st.info("Volume parity requires positive baseline and revised contribution. "
                    "Check price and cost before increasing volume.")
        if result["Margin %"] is not None:
            st.caption(f"Margin relative to the {target:g}% target  ·  "
                       f"{result['Margin %']-target:+.2f} percentage points. "
                       "A higher margin can coincide with lower gross profit.")
        else:
            st.caption("Zero volume leaves margin undefined.")
        _waterfall("Gross profit by scenario driver",
                   ["Current", "Price", "Unit cost", "Volume", "Scenario"],
                   [sales-cost, result["Price effect"], result["Cost effect"],
                    result["Volume effect"], result["Gross profit"]], "scenario_bridge")
        st.caption("Price and unit cost effects use current volume. Volume uses revised unit economics. "
                   "This illustration does not estimate demand.")
        out = pd.DataFrame([base, result])
        out.insert(0, "Case", ["Current", "Scenario"])
        out.insert(0, "Product", choice)
        out["Margin target %"] = target
        export_table(out, "Scenario comparison", "scenario_results")


def stress_panel(profit):
    with st.container(border=True):
        st.subheader("Profit exposure to a volume decline")
        drop = st.slider("Volume decline for leading products (%)", 0, 100, 10,
                         key="scenario_shock")
        scenarios = exposure(profit, drop)
        if scenarios.empty:
            st.info("No positive gross profit contributors in this selection.")
            return
        st.caption("Each row is a separate scenario. Leading products are ranked by positive "
                   "gross profit. Price and unit cost stay fixed. All other products, "
                   "including losses, remain in the total. No replacement sales are assumed.")
        last = scenarios.iloc[-1]
        st.write(f"A {drop}% volume decline across the leading {int(last['Top products'])} "
                 f"would reduce gross profit by {last['GP at risk']:,.2f}, "
                 f"leaving {last['Remaining GP']:,.2f} for the filtered portfolio.")
        st.caption("Review supply coverage for exposed products. Percentage decline is "
                   "undefined when starting portfolio gross profit is zero or negative.")
        export_table(scenarios, "Exposure by group size", "volume_exposure")


def growth_panel(monthly):
    with st.container(border=True):
        st.subheader("What changed gross profit?")
        result = bridge(monthly)
        if result is None:
            st.info("Choose consecutive years with at least one shared calendar month.")
            return
        st.caption(f"{result['From']} to {result['To']}  ·  Shared months {result['Months']}. "
                   "Only observed months present in both years are included. "
                   "A selected month can be partial. Check date coverage before comparing.")
        metric_grid([("Matched revenue growth", result["Revenue growth %"], 2, "%"),
                     ("Matched profit growth", result["GP growth %"], 2, "%"),
                     ("Weighted margin change", result["Margin change pp"], 2, " pp")],
                    "ni_growth_bridge")
        _waterfall("Gross profit change across matched months",
                   [str(result["From"]), "Revenue", "Margin", str(result["To"])],
                   [result[k] for k in ["Opening GP", "Revenue effect", "Margin effect",
                                        "Closing GP"]], "growth_bridge")
        st.write(f"Gross profit changed by {result['GP change']:+,.2f}. "
                 f"Revenue at the earlier margin accounts for {result['Revenue effect']:+,.2f}. "
                 f"The margin change at later revenue accounts for {result['Margin effect']:+,.2f}.")
        st.caption("This accounting breakdown includes product mix in the margin effect. "
                   "It cannot isolate the cause of a change. Growth rates require positive baselines.")
        export_table(pd.DataFrame([result]), "Matched-period breakdown", "growth_effects")


def opportunity_panel(df, target):
    """Mutually exclusive product gaps, grouped into at most three steps."""
    from src.nassau_review.analysis import checked, products, FinancialDataError
    try:
        table = products(checked(df),target)
    except FinancialDataError as error:
        st.warning(f"Check the order data before modelling opportunities. {error}")
        return
    gap = table.loc[table.Review].sort_values("Gap",ascending=False)
    base = float(table.Profit.sum())
    values = [base]
    labels = ["Actual"]
    notes = []
    for i,(_,r) in enumerate(gap.head(2).iterrows(),1):
        labels.append(f"Gap {i}")
        values.append(float(r.Gap))
        notes.append(f"Gap {i} · {r.Product} ({r.Priority})")
    if len(gap)>2:
        labels.append("Other gaps")
        values.append(float(gap.iloc[2:].Gap.sum()))
    labels.append("Scenario")
    values.append(base+float(gap.Gap.sum()))
    _waterfall("Gross profit if all product gaps closed", labels, values, "opportunity_gp")
    if notes:
        st.caption(" · ".join(notes))
    st.caption("Illustration at fixed revenue. Each product appears once, including monitored gaps. "
               "The order shows financial size. See the register below for action priority.")
