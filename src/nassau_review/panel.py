import streamlit as st
from .analysis import checked, products, persistence, sensitivity, FinancialDataError


def render_review(frame, target):
    with st.expander("Decision evidence  ·  Margin gaps and year-to-year checks", expanded=True):
        try:
            d = checked(frame)
        except FinancialDataError as error:
            st.error(f"Evidence unavailable. {error}")
            return
        p = products(d, target)
        margin = 100 * d["Gross Profit"].sum() / d.Sales.sum()
        st.caption("Current filters apply throughout. Product screen only. "
                   "Division and portfolio actions appear separately in the strategy view.")
        cols = st.columns(3)
        cols[0].metric("Weighted margin", f"{margin:.2f}%")
        cols[1].metric("Below target", f"{int(p.Review.sum())} / {len(p)}")
        cols[2].metric("Gap at unchanged revenue", f"{p.Gap.sum():,.2f}")
        st.caption(f"Controls passed for {len(d):,} lines. "
                   f"{int(d.Units.isna().sum())} missing unit counts. "
                   "Financial totals retain these lines. This screen uses no unit estimates.")
        rank, scenarios, history = st.tabs(["Review order", "Target sensitivity", "Historical check"])
        with rank:
            st.write(f"At {target:g}%, each gap equals target margin × sales less gross profit, "
                     "floored at zero. Surpluses elsewhere cannot offset it. "
                     "Products are sorted by priority, score, gap and name.")
            st.dataframe(p.drop(columns=["Review", "Cost"]).round(2))
            st.caption("Losses are critical. Monitor other shortfalls up to 0.25 pp. "
                       "Otherwise 60 points or more means High, below 60 means Medium. "
                       "Gap earns 75 × gap / (gap + 250) points, severity earns up to 15 at "
                       "20 pp and evidence earns up to 10 at 50 order lines. These are policy "
                       "assumptions. Gaps assume fixed sales.")
            st.download_button("Download product evidence", p.round(4).to_csv().encode("utf-8-sig"),
                               "margin_evidence.csv", "text/csv", key="nassau_evidence_export")
        with scenarios:
            st.write("The selected target is a policy choice. Compare it with targets five "
                     "percentage points either side, bounded at 0% and 100%. "
                     "Weighted margin divides total gross profit by total sales.")
            st.dataframe(sensitivity(d, target).round(2), hide_index=True)
            st.caption("Pilot a price or sourcing change against comparable unchanged orders. "
                       "Track units, returns and total gross profit after incremental costs "
                       "before expanding the pilot. The gap is not a forecast.")
        with history:
            r = persistence(d, target)
            if r is None:
                st.info("Select two consecutive order years to compare the same products.")
                return
            st.write(f"{r['From']} → {r['To']} · {r['Shared']} matched products · "
                     f"{r['Later only']} later only · {r['Earlier only']} earlier only")
            if not r["Shared"]:
                st.info("No shared product IDs for this selection.")
                return
            st.write(f"Below in both **{r['TP']}** · Earlier only below **{r['FP']}** · "
                     f"Later only below **{r['FN']}** · Neither below **{r['TN']}**")
            for c, key in zip(st.columns(3), ["Precision", "Recall", "Always review precision"]):
                c.metric(key, "N/A" if r[key] is None else f"{r[key]:.1f}%")
            st.caption("Among shared IDs, precision measures how many earlier flags persist. "
                       "Recall measures how many later flags were caught earlier. Flagging all "
                       "IDs gives the baseline precision. N/A means a zero denominator. "
                       "Only selected dates in the latest two years count. Partial years and "
                       "small samples limit comparisons. Constant unit economics can produce "
                       "perfect persistence without demonstrating any benefit from an action.")
