"""Small SVG charts based on the same aggregates as the visible cards."""
import plotly.graph_objects as go

BLUE, GREEN, AMBER = "#84B2FF", "#54D7AC", "#F8B562"


def figures(month, products, target):
    money, margin, division, revenue = (go.Figure() for _ in range(4))
    for field, name, color in [("Revenue","Revenue",BLUE),("Gross_Profit","Gross profit",GREEN),
                               ("Total_Cost","Cost",AMBER)]:
        money.add_scatter(x=month.Month.tolist(),y=month[field].tolist(),name=name,
                          mode="lines+markers",line_color=color,
                          hovertemplate="%{x|%b %Y} · %{y:,.2f}<extra>%{fullData.name}</extra>")
    margin.add_scatter(x=month.Month.tolist(),y=month["Gross Margin (%)"].tolist(),
                       mode="lines+markers",line_color=GREEN,showlegend=False,
                       hovertemplate="%{x|%b %Y} · %{y:.2f}%<extra></extra>")
    margin.add_hline(y=target,line_dash="dot",line_color=AMBER,annotation_text=f"{target:g}% target")
    margin.update_yaxes(ticksuffix="%")
    for fig in (money,margin):
        fig.update_xaxes(type="date",nticks=4,tickformat="%b<br>%Y")
    d = products.groupby("Division")[["Revenue","Gross_Profit"]].sum().sort_values("Revenue",ascending=False)
    for field, name, color in [("Revenue","Revenue",BLUE), ("Gross_Profit","Gross profit",GREEN)]:
        division.add_bar(x=d.index.tolist(),y=d[field].tolist(),marker_color=color,name=name,
                         hovertemplate="%{x} · %{y:,.2f}<extra>%{fullData.name}</extra>")
    p = products.sort_values("Revenue")
    revenue.add_bar(y=p["Product Name"].tolist(),x=p.Revenue.tolist(),orientation="h",
                    marker_color=BLUE,showlegend=False,hovertemplate="%{y}<br>%{x:,.2f}<extra></extra>")
    for f,title in zip((money,margin,division,revenue),
                       ("Monthly financial performance","Weighted gross margin",
                        "Division financial performance","Revenue by product")):
        f.update_layout(title=title,template="none",hovermode="closest")
    return money,margin,division,revenue
