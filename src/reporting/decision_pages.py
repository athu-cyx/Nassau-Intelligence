"""Vector charts and product decisions for the selected scope."""
from datetime import datetime, timezone
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from src.analytics.priority import ORDER, policy_note


def decision_page(c, line, metrics, products, monthly, target):
    c.showPage()
    def box(x,y,w,h,ink):
        c.setFillColor(HexColor(ink))
        c.rect(x,y,w,h,stroke=0,fill=1)
    def paragraph(y,text,width=512,size=10):
        for part in simpleSplit(text,"Helvetica",size,width):
            line(40,y,part,size)
            y -= size+3
        return y
    box(0,746,596,96,"#11243A")
    line(40,804,"NASSAU INTELLIGENCE     /     MANAGEMENT REVIEW",10,True,"#83E2CD")
    line(40,770,"Performance and priorities",23,True,"#FFFFFF")
    line(40,717,"Observed monthly results",14,True)
    fields = [("Revenue", "#265DB6"),("Gross_Profit","#007067")]
    values = monthly[["Revenue","Gross_Profit"]]
    lo, hi = min(0,values.min().min()), max(1,values.max().max())
    y = lambda n: 572 + 100*(n-lo)/(hi-lo)
    n = len(monthly)
    x = lambda i: 112 + 405*i/max(n-1,1)
    for v in set([lo,hi,0]):
        box(105,y(v),420,.6,"#C5D2DE")
        line(40,y(v)-3,f"{v:,.1f}",8)
    for i,(field,color) in enumerate(fields):
        line(340+100*i,717,field.replace("_"," "),10,True,color)
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(1.8)
        for j,v in enumerate(monthly[field]):
            if j:
                c.line(x(j-1),y(monthly[field].iloc[j-1]),x(j),y(v))
            c.setFillColor(HexColor(color))
            c.circle(x(j),y(v),2.3,fill=1,stroke=0)
    for j in sorted({0,n-1,*range(0,max(n-3,0),max(1,(n+3)//4))}):
        line(x(j)-15,553,monthly.Month.iloc[j],8)
    line(40,516,f"Review order at {target:g}% margin",14,True)
    p = products.assign(gap=(products.Revenue*target/100-products.Gross_Profit).clip(lower=0),
                        rank=products.Priority.map(ORDER))
    p = p[p.gap>1e-8].sort_values(["rank","Score","gap","Product Name"],
                                 ascending=[True,False,False,True]).head(4)
    if p.empty:
        line(40,483,"All selected products meet the target. Monitor demand and margin.",11)
    for j,(_,r) in enumerate(p.iterrows()):
        row = 487-j*62
        line(40,row,r["Product Name"],10,True)
        line(260,row,f"{r.Priority}   {r.Score:.2f}/100",9,True,"#007067")
        line(407,row,f"Gap   {r.gap:,.2f}",10,True)
        box(40,row-11,504,4,"#E1E9F0")
        box(40,row-11,504*r.gap/p.gap.max(),4,"#C46A28")
        paragraph(row-27,r["Recommended Action"],size=9)
    line(40,230,"Scope and evidence",13,True)
    end = paragraph(207,f"{metrics['records']:,} lines across {n} observed months. "
                    f"{metrics['missing_unit_records']} missing unit counts. "
                    f"{metrics['negative_profit_records']} loss-making lines. "
                    "Missing units suppress per-unit results. Monthly points omit unobserved months. "
                    "Gross margin uses total profit divided by total sales. Positive product profits "
                    "form the concentration base. Each product gap is floored at zero.",size=9.5)
    paragraph(end-12,policy_note(),size=9.5)
    line(40,42,"Generated "+datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC"),9)
    line(495,42,"02 / 02",9,True)
