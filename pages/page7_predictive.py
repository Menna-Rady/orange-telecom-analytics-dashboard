# =====================================================================
# pages/page7_predictive.py — Predictive Model (Logistic Regression)
# =====================================================================
from dash import dcc, html
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

from theme import ORANGE, CHURN_RED, RETAIN_GREEN, FONT
from components import kpi_card, chart_card, info_box, section_header
from calculations import MODEL


def layout():
    kpis = dbc.Row([
        dbc.Col(kpi_card("bi-bullseye", "Accuracy", f"{MODEL['accuracy']*100:.1f}%"), width=2),
        dbc.Col(kpi_card("bi-crosshair", "Precision", f"{MODEL['precision']*100:.1f}%"), width=2),
        dbc.Col(kpi_card("bi-search", "Recall", f"{MODEL['recall']*100:.1f}%"), width=2),
        dbc.Col(kpi_card("bi-balance-scale", "F1 Score", f"{MODEL['f1']:.3f}"), width=2),
        dbc.Col(kpi_card("bi-graph-up-arrow", "AUC", f"{MODEL['auc']:.3f}"), width=2),
        dbc.Col(kpi_card("bi-cpu-fill", "Algorithm", MODEL["algorithm"]), width=2),
    ], style={"marginBottom": "16px"})

    cm = MODEL["confusion_matrix"]
    z = [[cm["TN"], cm["FP"]], [cm["FN"], cm["TP"]]]
    cm_fig = go.Figure(data=go.Heatmap(
        z=z, x=["Predicted: No Churn", "Predicted: Churn"], y=["Actual: No Churn", "Actual: Churn"],
        colorscale=[[0, "#FFF3E6"], [1, ORANGE]], showscale=False,
        text=z, texttemplate="%{text}", textfont={"size": 18},
    ))
    cm_fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300, font=dict(family=FONT))

    drivers = MODEL["positive_drivers"] + MODEL["negative_drivers"]
    drivers_sorted = sorted(drivers, key=lambda x: x[1])
    labels = [d[0] for d in drivers_sorted]
    values = [d[1] for d in drivers_sorted]
    colors = [CHURN_RED if v > 0 else RETAIN_GREEN for v in values]
    drivers_fig = go.Figure(data=[go.Bar(x=values, y=labels, orientation="h", marker_color=colors,
                                          text=[f"{v:+.2f}" for v in values], textposition="outside")])
    drivers_fig.update_layout(margin=dict(t=10, b=30, l=10, r=60), height=380,
                               xaxis_title="Standardized coefficient (churn direction)", font=dict(family=FONT))

    return html.Div([
        info_box("bi-exclamation-triangle-fill", "Scope note", html.Div(
            "This is an analytical model trained on a public benchmark dataset (Telco Customer Churn, 7,043 rows) "
            "for academic/portfolio purposes. It is NOT a production Orange churn model and was not trained on "
            "real Orange customer data."
        )),
        kpis,
        dbc.Row([
            chart_card("bi-grid-3x3", "Confusion Matrix (test set, n=1,409)", dcc.Graph(figure=cm_fig, config={"displayModeBar": False}), width=5),
            chart_card("bi-list-ol", "Top Coefficients / Drivers of Churn", dcc.Graph(figure=drivers_fig, config={"displayModeBar": False}), width=7),
        ]),
        section_header("bi-journal-check", "Metric Explanations"),
        dbc.Row([
            dbc.Col(info_box("bi-bullseye", "Accuracy", "Share of all predictions (churn or not) the model got right: 75.3%. Can be misleading with imbalanced classes."), width=6),
            dbc.Col(info_box("bi-crosshair", "Precision", "Of everyone the model flagged as likely to churn, 52.3% actually churned. Lower precision = more false alarms in a retention campaign."), width=6),
        ]),
        dbc.Row([
            dbc.Col(info_box("bi-search", "Recall", "Of everyone who actually churned, the model caught 78.8% of them. High recall matters when the cost of missing a churner (lost revenue) outweighs the cost of a wasted retention offer."), width=6),
            dbc.Col(info_box("bi-graph-up-arrow", "AUC (0.844)", "Probability the model ranks a random churner higher-risk than a random non-churner. 0.5 = random guessing, 1.0 = perfect separation. 0.844 indicates strong discriminative power."), width=6),
        ]),
        info_box("bi-arrow-repeat", "Why recall was prioritized over precision here",
                 "Retention campaigns are usually cheaper than losing a customer outright, so a model tuned toward "
                 "higher recall (catching more true churners, even at the cost of some false positives) is generally "
                 "the right business trade-off for churn prevention."),
    ])
