# =====================================================================
# pages/page1_overview.py — Executive Overview
# =====================================================================
from dash import dcc, html
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

from theme import ORANGE, GREY, CHURN_RED, RETAIN_GREEN, CARD_BORDER, FONT
from components import kpi_card, chart_card, info_box


def layout(m: dict, click_dim, click_val):
    kpi_cards = dbc.Row([
        dbc.Col(kpi_card("bi-people-fill", "Total Customers", f"{m['total']:,}"), width=2),
        dbc.Col(kpi_card("bi-person-x-fill", "Churned Customers", f"{m['churned']:,}"), width=2),
        dbc.Col(kpi_card("bi-graph-down-arrow", "Churn Rate", f"{m['churn_rate']*100:.2f}%", value_color=CHURN_RED), width=2),
        dbc.Col(kpi_card("bi-cash-coin", "Avg Monthly Charges", f"${m['avg_charges']:.2f}"), width=3),
        dbc.Col(kpi_card("bi-calendar3", "Avg Tenure", f"{m['avg_tenure']:.1f} mo"), width=3),
    ], style={"marginBottom": "16px"})

    donut_pull = [0.08 if (click_dim == "churn" and lbl == click_val) else 0
                  for lbl in m["donut_counts"].index.tolist()]
    donut_fig = go.Figure(data=[go.Pie(
        labels=m["donut_counts"].index.tolist(), values=m["donut_counts"].values.tolist(),
        hole=0.6, marker=dict(colors=[RETAIN_GREEN, CHURN_RED]),
        textinfo="label+percent", sort=False, pull=donut_pull,
    )])
    donut_fig.update_layout(
        showlegend=True, legend=dict(orientation="h", y=-0.1),
        margin=dict(t=10, b=10, l=10, r=10), height=280,
        annotations=[dict(text=f"{m['total']:,}<br>Total", x=0.5, y=0.5, font_size=13, showarrow=False)],
        font=dict(family=FONT), clickmode="event",
    )

    bar_colors = []
    for c in m["by_contract"].index:
        base = CHURN_RED if c == "Month-to-month" else ORANGE
        if click_dim == "contract" and click_val is not None and c != click_val:
            base = "#D9D9D9"
        bar_colors.append(base)

    bar_fig = go.Figure(data=[go.Bar(
        x=m["by_contract"].values, y=m["by_contract"].index, orientation="h",
        marker_color=bar_colors, text=[f"{v:.2f}%" for v in m["by_contract"].values],
        textposition="outside",
    )])
    bar_fig.update_layout(
        margin=dict(t=10, b=30, l=10, r=40), height=280, xaxis_title="Churn Rate (%)",
        font=dict(family=FONT), clickmode="event",
        xaxis=dict(range=[0, max(50, m["by_contract"].max() * 1.15 if len(m["by_contract"]) else 50)]),
    )

    top_contract = m["by_contract"].idxmax() if len(m["by_contract"]) and m["by_contract"].max() > 0 else "N/A"
    takeaways = info_box("bi-bullseye", "Key Takeaways", html.Ul([
        html.Li(f"Overall churn rate is {m['churn_rate']*100:.1f}% "
                f"({m['churned']:,} of {m['total']:,} customers) for the current selection."),
        html.Li(f"Highest-churn contract type in this view: {top_contract}."),
        html.Li("Churned customers have significantly shorter average tenure and pay significantly "
                "higher monthly charges than retained customers (both Welch p < 0.001 — see Page 5)."),
        html.Li("Contract type is the single strongest structural churn lever in this dataset "
                "(χ² = 1184.60, p < 0.001) — see Page 5 for the full audited test."),
    ]))

    return html.Div([
        kpi_cards,
        dbc.Row([
            chart_card("bi-pie-chart-fill", "Churn Split",
                       dcc.Graph(id="donut-chart", figure=donut_fig, config={"displayModeBar": False}),
                       help_text="click a slice to cross-filter", width=5),
            chart_card("bi-bar-chart-fill", "Which Contract Type Has the Highest Churn Rate?",
                       dcc.Graph(id="bar-chart", figure=bar_fig, config={"displayModeBar": False}),
                       help_text="click a bar to cross-filter", width=7),
        ]),
        takeaways,
    ])
