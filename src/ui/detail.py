"""One-product view scoped to the current global filters."""
import streamlit as st
from src.analytics.eda import monthly_summary
from src.analytics.brief import comparisons
from src.ui.filters import apply_filters
from dataclasses import replace
import pandas as pd


def product_detail(df, products, filters, full):
    target = filters.margin_threshold
    with st.container(border=True):
        st.subheader("Product drill-down")
        choices = products.sort_values("Product Name").set_index("Product ID")
        names = {k: f"{v} · {k}" for k, v in choices["Product Name"].items()}
        if st.session_state.get("ni_detail_sku") not in names:
            st.session_state.pop("ni_detail_sku", None)
        sku = st.selectbox("Inspect a product", list(names), format_func=names.get,
                           key="ni_detail_sku")
        row = choices.loc[sku]
        group = df.loc[df["Product ID"].eq(sku)]
        p, score = row.Priority,row.Score
        gap = max(0, target * row.Revenue / 100 - row.Gross_Profit)
        st.write(f"**{row['Product Name']}** · {len(group):,} lines · {p} · "
                 f"Score {score:.2f}/100 · Gap {gap:,.2f} at {target:g}%")
        for col, label, value in zip(st.columns(3), ["Revenue", "Gross profit", "Margin"],
                [f"{row.Revenue:,.2f}", f"{row.Gross_Profit:,.2f}", f"{row['Gross Margin (%)']:.2f}%"]):
            col.metric(label, value)
        month = monthly_summary(group)[["Month", "Revenue", "Gross_Profit", "Gross Margin (%)"]]
        month = month.rename(columns={"Gross_Profit":"Gross profit"})
        def fmt(value,unit=""):
            return f"{value:,.2f}{unit}" if pd.notna(value) else "Unavailable"
        qty = "Incomplete" if row["Missing Unit Records"] else f"{row.Units:,.0f}"
        st.write(f"Cost **{row.Total_Cost:,.2f}** · Units **{qty}** · Profit per unit "
                 f"**{fmt(row['Profit per Unit'])}** · Unit coverage **{row['Unit Data Coverage (%)']:.1f}%**")
        st.write(f"Filtered revenue share {row['Revenue Contribution (%)']:.2f}% · "
                 f"Profit share {fmt(row['Profit Contribution (%)'],'%')} · "
                 f"Shortfall {max(0,target-row['Gross Margin (%)']):.2f} pp · {row['Margin severity']}")
        st.info(row["Recommended Action"])
        if len(group) < 10:
            st.caption("Limited evidence. Fewer than ten order lines support this result.")
        if full is not None:
            scope = replace(filters, product_search="", division="All divisions")
            all_rows = apply_filters(full,scope)
            division = all_rows[all_rows.Division.eq(row.Division)]
            def gm(d):
                return 100*d["Gross Profit"].sum()/d.Sales.sum()
            st.caption(f"Same dates across all products · {row.Division} margin {gm(division):.2f}% "
                       f"· Portfolio margin {gm(all_rows):.2f}%")
            delta,note = comparisons(full[full["Product ID"].eq(sku)],scope)
            st.caption(note)
            if delta:
                st.write(" · ".join(f"{k} {fmt(v, ' pp' if k=='Gross Margin' else '%')}"
                                    for k,v in delta.items()))
        from src.ui.components import render_chart
        import plotly.graph_objects as go
        fig = go.Figure()
        for field,color in [("Revenue","#84B2FF"),("Gross profit","#54D7AC")]:
            fig.add_bar(x=month.Month.tolist(),y=month[field].tolist(),name=field,
                        marker_color=color,hovertemplate="%{x} · %{y:,.2f}<extra>%{fullData.name}</extra>")
        fig.update_layout(title="Observed monthly results",height=340,legend_orientation="h")
        fig.update_xaxes(type="category",nticks=5)
        render_chart(fig,"sku_month")
        st.dataframe(month.round(2), hide_index=True, height=min(230, 40 + len(month)*36))
        st.download_button("Download product history", month.to_csv(index=False).encode("utf-8-sig"),
                           "product-history.csv", "text/csv", key="ni_detail_csv", on_click="ignore")
