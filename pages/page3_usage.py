# =====================================================================
# pages/page3_usage.py — Telecom Usage & Service Quality
# Independent dataset (100,000 rows). Uses ITS OWN local filter
# (Customer Value Segment) — not the Telco-churn sidebar filters,
# since the two datasets share no valid key.
# =====================================================================
from dash import dcc, html
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px

from theme import ORANGE, CHURN_RED, RETAIN_GREEN, SELECT_BLUE, FONT, CARD_BORDER, GREY
from components import kpi_card, chart_card, info_box
from data_loader import telecom, SEGMENT_ORDER
from calculations import TELECOM


def _filtered(segment):
    if not segment or segment == "All":
        return telecom
    return telecom[telecom["CustomerValueSegment"] == segment]


def controls(segment):
    return html.Div([
        html.Span("Customer Value Segment: ", style={"fontSize": "12px", "fontWeight": "600", "marginRight": "8px"}),
        dcc.Dropdown(
            id="telecom-segment-filter",
            options=[{"label": "All Segments", "value": "All"}] + [{"label": s, "value": s} for s in SEGMENT_ORDER],
            value=segment or "All", clearable=False, style={"width": "260px", "display": "inline-block", "fontSize": "12px"},
        ),
    ], style={"display": "flex", "alignItems": "center", "marginBottom": "14px"})


def charts(segment):
    df = _filtered(segment)
    total = len(df)
    churn_rate = df["churn"].mean() * 100 if total else 0

    kpis = dbc.Row([
        dbc.Col(kpi_card("bi-people-fill", "Customers (segment)", f"{total:,}"), width=2),
        dbc.Col(kpi_card("bi-graph-down-arrow", "Churn Rate", f"{churn_rate:.2f}%", value_color=CHURN_RED), width=2),
        dbc.Col(kpi_card("bi-cash-coin", "Avg Revenue / Customer", f"${df['avgrev'].mean():.2f}"), width=2),
        dbc.Col(kpi_card("bi-telephone-outbound", "Avg Minutes of Use", f"{df['avgmou'].mean():,.0f}"), width=2),
        dbc.Col(kpi_card("bi-x-octagon", "Avg Dropped Calls", f"{df['drop_vce_Mean'].mean():.2f}"), width=2),
        dbc.Col(kpi_card("bi-cpu", "Avg Equipment Age", f"{df['DeviceAgeYears'].mean():.1f} yrs"), width=2),
    ], style={"marginBottom": "16px"})

    # Churn by segment (always show full population split, unaffected by segment filter, for context)
    seg_fig = go.Figure(data=[go.Bar(
        x=TELECOM["by_segment_churn"].index, y=TELECOM["by_segment_churn"].values,
        marker_color=[SELECT_BLUE, ORANGE, CHURN_RED], text=[f"{v:.1f}%" for v in TELECOM["by_segment_churn"].values],
        textposition="outside",
    )])
    seg_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, yaxis_title="Churn Rate (%)", font=dict(family=FONT))

    # Dropped calls by churn (box) — the validated Welch test lives here
    dc_fig = px.box(df, x="ChurnLabel", y="drop_vce_Mean", color="ChurnLabel",
                     color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN}, points=False)
    dc_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, showlegend=False, font=dict(family=FONT),
                          yaxis_title="Mean Dropped Calls")

    # Revenue distribution by churn
    rev_fig = px.histogram(df.sample(min(20000, len(df)), random_state=1) if len(df) else df,
                            x="avgrev", color="ChurnLabel", nbins=40, barmode="overlay", opacity=0.7,
                            color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN})
    rev_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, font=dict(family=FONT),
                           legend=dict(orientation="h", y=-0.2), xaxis_title="Avg Revenue ($)")

    # Equipment age vs churn
    eq = df.groupby(df["DeviceAgeYears"].round(0))["churn"].mean().mul(100).dropna()
    eq_fig = go.Figure(data=[go.Scatter(x=eq.index, y=eq.values, mode="lines+markers", line=dict(color=ORANGE, width=3))])
    eq_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, font=dict(family=FONT),
                          xaxis_title="Equipment Age (years, rounded)", yaxis_title="Churn Rate (%)")

    # Blocked vs dropped calls scatter (service quality)
    sample = df.sample(min(4000, len(df)), random_state=1) if len(df) else df
    quality_fig = px.scatter(sample, x="drop_vce_Mean", y="blck_vce_Mean", color="ChurnLabel",
                              color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN}, opacity=0.5)
    quality_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, font=dict(family=FONT),
                               xaxis_title="Dropped Calls (mean)", yaxis_title="Blocked Calls (mean)",
                               legend=dict(orientation="h", y=-0.2))

    # Customer care calls vs churn
    care_fig = px.box(df, x="ChurnLabel", y="custcare_Mean", color="ChurnLabel",
                       color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN}, points=False)
    care_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, showlegend=False, font=dict(family=FONT),
                            yaxis_title="Customer Care Calls (mean)")

    validated_box = info_box("bi-patch-check-fill", "Validated Statistical Result (fixed — not recalculated per filter)", html.Div([
        html.Div(f"Welch t-test — Dropped Calls, Churned vs. Retained (full 100,000-row population):"),
        html.Div(f"t = {TELECOM['welch_dropped_calls']['t']:.2f},  p ≈ {TELECOM['welch_dropped_calls']['p']:.2e}",
                  style={"fontWeight": "700", "color": ORANGE, "marginTop": "4px"}),
        html.Div("Here is the part that trips people up: the t value is negative because the churned group averages "
                 f"{TELECOM['dropped_calls_by_churn']['Yes (Churned)']['mean']:.2f} dropped calls, while retained "
                 f"customers average {TELECOM['dropped_calls_by_churn']['No (Retained)']['mean']:.2f}. The difference "
                 "is small and runs opposite to the intuitive service-quality story. With 100,000 rows it is still "
                 "statistically detectable, so treat it as one modest signal, not the sole cause of churn.",
                 style={"marginTop": "6px", "color": GREY}),
    ]))

    return html.Div([
        kpis,
        dbc.Row([
            chart_card("bi-gem", "Churn Rate by Customer Value Segment (full population)", dcc.Graph(figure=seg_fig, config={"displayModeBar": False}), width=6),
            chart_card("bi-x-octagon-fill", "Dropped Calls by Churn Status", dcc.Graph(figure=dc_fig, config={"displayModeBar": False}), width=6),
        ]),
        dbc.Row([
            chart_card("bi-cash-coin", "Revenue Distribution by Churn Status", dcc.Graph(figure=rev_fig, config={"displayModeBar": False}), width=6),
            chart_card("bi-cpu", "Churn Rate vs. Equipment Age", dcc.Graph(figure=eq_fig, config={"displayModeBar": False}), width=6),
        ]),
        dbc.Row([
            chart_card("bi-reception-4", "Service Quality: Dropped vs. Blocked Calls", dcc.Graph(figure=quality_fig, config={"displayModeBar": False}), width=6),
            chart_card("bi-headset", "Customer Care Calls by Churn Status", dcc.Graph(figure=care_fig, config={"displayModeBar": False}), width=6),
        ]),
        validated_box,
    ], id="telecom-charts-container")


def layout(segment="All"):
    return html.Div([controls(segment), charts(segment)])
