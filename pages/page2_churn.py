# =====================================================================
# pages/page2_churn.py — Customer & Churn Analysis (deeper dive)
# =====================================================================
from dash import dcc, html
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px

from theme import ORANGE, CHURN_RED, RETAIN_GREEN, FONT
from components import chart_card, info_box
from data_loader import telco


def layout(filtered, m: dict, click_dim, click_val):
    # Churn by tenure group
    tenure_fig = go.Figure(data=[go.Bar(
        x=m["by_tenure"].index, y=m["by_tenure"].values, marker_color=ORANGE,
        text=[f"{v:.1f}%" for v in m["by_tenure"].values], textposition="outside",
    )])
    tenure_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280,
                              yaxis_title="Churn Rate (%)", font=dict(family=FONT))

    # Churn by internet service
    internet_fig = go.Figure(data=[go.Bar(
        x=m["by_internet"].values, y=m["by_internet"].index, orientation="h", marker_color=ORANGE,
        text=[f"{v:.1f}%" for v in m["by_internet"].values], textposition="outside",
    )])
    internet_fig.update_layout(margin=dict(t=10, b=30, l=10, r=60), height=280,
                                xaxis_title="Churn Rate (%)", font=dict(family=FONT))

    # Churn by payment method
    payment_fig = go.Figure(data=[go.Bar(
        x=m["by_payment"].values, y=m["by_payment"].index, orientation="h", marker_color=CHURN_RED,
        text=[f"{v:.1f}%" for v in m["by_payment"].values], textposition="outside",
    )])
    payment_fig.update_layout(margin=dict(t=10, b=30, l=10, r=100), height=280,
                               xaxis_title="Churn Rate (%)", font=dict(family=FONT))

    # Customer value segment vs churn (stacked)
    seg = m["seg_counts"]
    segment_fig = go.Figure()
    segment_fig.add_bar(name="Retained", x=seg.index, y=seg.get("No", 0), marker_color=RETAIN_GREEN)
    segment_fig.add_bar(name="Churned", x=seg.index, y=seg.get("Yes", 0), marker_color=CHURN_RED)
    segment_fig.update_layout(barmode="stack", margin=dict(t=10, b=30, l=10, r=10), height=280,
                               font=dict(family=FONT), legend=dict(orientation="h", y=-0.15))

    # Monthly charges by churn (box)
    mc_fig = px.box(filtered, x="Churn", y="MonthlyCharges", color="Churn",
                     color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN})
    mc_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, showlegend=False, font=dict(family=FONT))

    # Tenure by churn (box)
    tn_fig = px.box(filtered, x="Churn", y="tenure", color="Churn",
                     color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN})
    tn_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, showlegend=False, font=dict(family=FONT))

    # Customer distribution (tenure histogram)
    dist_fig = px.histogram(filtered, x="tenure", color="Churn", nbins=30, barmode="overlay", opacity=0.7,
                             color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN})
    dist_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, font=dict(family=FONT),
                            legend=dict(orientation="h", y=-0.2))

    takeaway = info_box("bi-lightbulb", "What does this tell us?", html.Ul([
        html.Li("Churn is concentrated in the first 12 months of tenure — new customers are the most "
                "fragile segment and the ones most worth protecting with onboarding offers."),
        html.Li("Fiber-optic internet customers churn at a visibly higher rate than DSL customers, "
                "despite generating higher revenue per customer — a service-quality or price-perception signal."),
        html.Li("Electronic check payers churn far more than customers on automatic bank/credit-card payment — "
                "friction at renewal/payment time is a plausible driver."),
        html.Li("High-value segment customers churn at 34.24%, versus 16.06% for low-value customers — the "
                "opposite of the intuitive direction, so check this chart before making segment-level claims."),
    ]))

    return html.Div([
        dbc.Row([
            chart_card("bi-clock-history", "Churn Rate by Tenure Group", dcc.Graph(figure=tenure_fig, config={"displayModeBar": False}), width=6),
            chart_card("bi-wifi", "Churn Rate by Internet Service", dcc.Graph(figure=internet_fig, config={"displayModeBar": False}), width=6),
        ]),
        dbc.Row([
            chart_card("bi-credit-card-2-front", "Churn Rate by Payment Method", dcc.Graph(figure=payment_fig, config={"displayModeBar": False}), width=6),
            chart_card("bi-gem", "Customer Value Segment vs. Churn", dcc.Graph(figure=segment_fig, config={"displayModeBar": False}), width=6),
        ]),
        dbc.Row([
            chart_card("bi-cash-stack", "Monthly Charges by Churn", dcc.Graph(figure=mc_fig, config={"displayModeBar": False}), width=4),
            chart_card("bi-hourglass-split", "Tenure by Churn", dcc.Graph(figure=tn_fig, config={"displayModeBar": False}), width=4),
            chart_card("bi-bar-chart-steps", "Customer Distribution by Tenure", dcc.Graph(figure=dist_fig, config={"displayModeBar": False}), width=4),
        ]),
        takeaway,
    ])
