"""One-product view scoped to the current global filters."""
import streamlit as st
from src.analytics.eda import monthly_summary
from src.analytics.priority import decision


def product_detail(df, products, target):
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
        p, score = decision(row.Revenue, row.Gross_Profit, len(group), target)
        gap = max(0, target * row.Revenue / 100 - row.Gross_Profit)
        st.write(f"**{row['Product Name']}** · {len(group):,} lines · {p} · "
                 f"Score {score:.2f}/100 · Gap {gap:,.2f} at {target:g}%")
        for col, label, value in zip(st.columns(3), ["Revenue", "Gross profit", "Margin"],
                [f"{row.Revenue:,.2f}", f"{row.Gross_Profit:,.2f}", f"{row['Gross Margin (%)']:.2f}%"]):
            col.metric(label, value)
        month = monthly_summary(group)[["Month", "Revenue", "Gross_Profit", "Gross Margin (%)"]]
        month = month.rename(columns={"Gross_Profit":"Gross profit"})
        st.dataframe(month.round(2), hide_index=True, height=min(230, 40 + len(month)*36))
        st.download_button("Download product history", month.to_csv(index=False).encode("utf-8-sig"),
                           "product-history.csv", "text/csv", key="ni_detail_csv")
