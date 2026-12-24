from html import escape
from io import BytesIO
import streamlit as st
from src.analytics.brief import findings, comparisons
from src.analytics.eda import monthly_summary
from src.analytics.kpis import calculate_kpis
from src.analytics.profitability import analyze_products
from src.ui.filters import apply_filters


@st.cache_data(show_spinner=False, max_entries=32)
def overview_data(full, filters):
    df = apply_filters(full, filters)
    p, _ = analyze_products(df, filters.margin_threshold)
    metrics = calculate_kpis(df)
    monthly = monthly_summary(df)
    changes, note = comparisons(full,filters)
    rows = findings(p,filters.margin_threshold)
    change = changes.get("Gross Margin")
    if change is not None:
        rows.append(("Margin direction", f"Matched margin changed {change:+.2f} pp year over year. "
                     "Compare product mix and cost ratios before attributing the change."))
    return metrics, p, monthly, (changes,note), rows


def display(label, value, decimals, suffix, total):
    if value is None:
        return "Unavailable", "Insufficient observations"
    if label == "Below Target":
        return f"{value}/{total}", f"{value} of {total} products below the selected margin"
    exact = f"{value:,.{decimals}f}{suffix}"
    if label in ("Total Revenue", "Gross Profit", "Manufacturing Cost"):
        for scale, unit in [(1e9,"B"), (1e6,"M"), (1e3,"K")]:
            if abs(value) >= scale:
                return f"{value/scale:,.2f}{unit}", exact
    if label in ("Profit per Unit", "Margin Volatility"):
        return f"{value:.2f}{suffix}", f"{value:.6f}{suffix}"
    return exact, exact


def comparison(label, deltas):
    change = deltas.get(label)
    if change is None:
        return None
    unit = " pp" if label == "Gross Margin" else "%"
    return f"{change:+.2f}{unit} YoY" if abs(change) >= .005 else f"0.00{unit} YoY"


def report(filters, rows, metrics, note, deltas, products=None, monthly=None):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import simpleSplit
    from reportlab.lib.pagesizes import A4
    stream = BytesIO()
    c = Canvas(stream, pagesize=A4)
    c.setTitle("Nassau Intelligence | Executive brief")
    def line(x, y, text, size=11, bold=False, ink="#182638"):
        c.setFillColor(HexColor(ink))
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, text)
    c.setFillColor(HexColor("#11243A"))
    c.rect(0, 715, A4[0], 130, stroke=0, fill=1)
    line(40, 801, "NASSAU INTELLIGENCE    /    FINANCIAL PERFORMANCE", 10, True, "#83E2CD")
    line(40, 761, "Executive brief", 26, True, "#FFFFFF")
    line(40, 734, f"{filters.start_date}  to  {filters.end_date}    |    {filters.division}    |    "
         f"{metrics['records']:,} order lines", 11, False, "#FFFFFF")
    query = " ".join(filters.product_search.split()) or "All products"
    line(40, 691, f"Product search   {query[:58]}{'...' if len(query)>58 else ''}", 10)
    for i, (label, key) in enumerate([("Total Revenue","total_revenue"), ("Gross Profit","gross_profit"),
                                     ("Gross Margin","gross_margin_percent"), ("Manufacturing Cost","total_cost")]):
        y = 655 - i*22
        line(40,y,label)
        line(231,y,f"{metrics[key]:,.2f}" + ("%" if i==2 else ""),12,True)
        line(385,y,comparison(label,deltas) or "YoY unavailable",10)
    for i, bit in enumerate(simpleSplit(note, "Helvetica", 9, 510)):
        line(40,565-i*12,bit,9)
    y = 514
    for label, sentence in rows:
        line(40,y,label.upper(),10,True,"#007067")
        for bit in simpleSplit(sentence, "Helvetica", 12, 508):
            y -= 18
            line(40,y,bit,12)
        y -= 27
    line(40,122,"Interpretation",11,True)
    line(40,101,"Amounts use the unspecified source currency. Gross profit excludes other operating expenses.",10)
    line(40,85,"Cost reductions are illustrative. Verify supplier terms, quality and demand before acting.",10)
    line(40,45,"Nassau Candy Distributor    /    Unified Mentor",9,True,"#007067")
    if products is not None and monthly is not None:
        from src.reporting.decision_pages import decision_page
        line(495,45,"01 / 02",9,True)
        decision_page(c,line,metrics,products,monthly,filters.margin_threshold)
    c.save()
    return stream.getvalue()


def render_brief(filters, rows, metrics, note, deltas, products, monthly):
    with st.container(border=True, key="ni_brief"):
        left, right = st.columns([3,1])
        left.subheader("Key Business Insights")
        slot = right.empty()
        colors = ["#6adfc0" if metrics["gross_margin_percent"] >= filters.margin_threshold else "#ffa79b",
                  "#ffa79b" if products["Margin Risk Flag"].any() else "#6adfc0",
                  "#ffcb81", "#b8c5ff", "#6adfc0", "#b8c5ff"]
        html = "".join(
            f'<div class="ni-line" style="--ink:{color}"><b>{escape(label)}</b>'
            f'<span>{escape(sentence)}</span></div>'
            for color,(label,sentence) in zip(colors,rows)
        )
        st.markdown("""<style>
        .st-key-ni_brief {background:linear-gradient(115deg,#112032,#10151e);padding:16px!important}
        .st-key-ni_brief h3 {color:#f4f8ff}
        .ni-line {display:grid;grid-template-columns: minmax(160px,24%) 1fr;gap:12px;
        padding:10px 0;border-top:1px solid #ffffff19;color:#e5eefa;font-size:.92rem;line-height:1.45}
        .ni-line b {color:var(--ink);font-weight:600}
        @media(max-width:680px){.ni-line{grid-template-columns:1fr;gap:3px}}
        </style>""" + html, unsafe_allow_html=True)

    return slot


@st.cache_data(show_spinner=False, max_entries=12, ttl=600)
def build_pdf(f,r,m,n,d,p,t):
    return report(f,r,m,n,d,p,t)


def offer_pdf(slot,filters,rows,metrics,note,deltas,products,monthly):
    try:
        payload = build_pdf(filters,rows,metrics,note,deltas,products,monthly)
    except (OSError,ValueError,TypeError,KeyError,ImportError,ArithmeticError) as err:
        slot.warning(f"PDF unavailable ({type(err).__name__}). Use the CSV below.")
    else:
        slot.download_button("Download brief · PDF",payload,"Nassau-Executive-Brief.pdf",
                             "application/pdf", on_click="ignore")
