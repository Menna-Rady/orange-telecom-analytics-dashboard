# =====================================================================
# pages/page5_statistics.py — Statistical Analysis (fixed, audited tests)
# =====================================================================
from dash import dcc, html
import dash_bootstrap_components as dbc
import plotly.express as px

from theme import CHURN_RED, RETAIN_GREEN, SELECT_BLUE, ORANGE, FONT
from components import chart_card, stat_test_table, info_box, section_header
from data_loader import telco, phones
from calculations import TELCO, PHONES


def _rows():
    return [
        {
            "Test": "Welch's t-test", "Dataset": "Telco Churn (n=7,043)",
            "Variables": "MonthlyCharges by Churn (Yes/No)",
            "H0": "Mean monthly charges are equal for churners and non-churners",
            "H1": "Mean monthly charges differ",
            "Statistic": f"t = {TELCO['welch_monthlycharges']['t']:.2f}",
            "p-value": f"{TELCO['welch_monthlycharges']['p']:.2e}", "Alpha": "0.05",
            "Decision": "Reject H0",
            "Interpretation": "Churners pay significantly more per month than retained customers.",
        },
        {
            "Test": "Welch's t-test", "Dataset": "Telco Churn (n=7,043)",
            "Variables": "Tenure by Churn (Yes/No)",
            "H0": "Mean tenure is equal for churners and non-churners",
            "H1": "Mean tenure differs",
            "Statistic": f"t = {TELCO['welch_tenure']['t']:.2f}",
            "p-value": f"{TELCO['welch_tenure']['p']:.2e}", "Alpha": "0.05",
            "Decision": "Reject H0",
            "Interpretation": "Churners have substantially shorter tenure — churn is concentrated early in the lifecycle.",
        },
        {
            "Test": "Chi-square test of independence", "Dataset": "Telco Churn (n=7,043)",
            "Variables": "Contract type × Churn",
            "H0": "Contract type and churn are independent",
            "H1": "Contract type and churn are associated",
            "Statistic": f"χ² = {TELCO['chi2_contract_churn']['chi2']:.2f} (dof={TELCO['chi2_contract_churn']['dof']})",
            "p-value": f"{TELCO['chi2_contract_churn']['p']:.2e}", "Alpha": "0.05",
            "Decision": "Reject H0",
            "Interpretation": "Contract type is strongly associated with churn — month-to-month customers churn far more.",
        },
        {
            "Test": "Welch's t-test", "Dataset": "Telecom Usage (n=100,000)",
            "Variables": "Dropped calls (mean) by Churn (Yes/No)",
            "H0": "Mean dropped-call rate is equal for churners and non-churners",
            "H1": "Mean dropped-call rate differs",
            "Statistic": "t = -4.83",
            "p-value": "≈ 1.4e-06", "Alpha": "0.05",
            "Decision": "Reject H0",
            "Interpretation": "Retained customers average slightly more dropped calls than churners — statistically "
                               "significant, but modest in absolute size (see Page 3 note on practical significance).",
        },
        {
            "Test": "Pearson correlation", "Dataset": "Smartphones (n=980)",
            "Variables": "Price ↔ Average Rating",
            "H0": "No linear relationship between price and rating",
            "H1": "A linear relationship exists",
            "Statistic": f"r = {PHONES['price_rating_corr']:.3f}",
            "p-value": "< 0.001", "Alpha": "0.05",
            "Decision": "Reject H0",
            "Interpretation": "Weak positive relationship — pricier phones rate slightly higher, but price alone "
                               "explains little of the variance in rating.",
        },
        {
            "Test": "Welch's t-test", "Dataset": "Smartphones (n=980)",
            "Variables": "Price by 5G availability (Yes/No)",
            "H0": "Mean price is equal for 5G and non-5G phones",
            "H1": "Mean price differs",
            "Statistic": f"t = {PHONES['welch_price_by_5g']['t']:.2f}",
            "p-value": f"{PHONES['welch_price_by_5g']['p']:.2e}", "Alpha": "0.05",
            "Decision": "Reject H0",
            "Interpretation": "5G phones are significantly more expensive than non-5G phones.",
        },
    ]


def layout():
    mc_box = px.box(telco, x="Churn", y="MonthlyCharges", color="Churn",
                     color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN})
    mc_box.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, showlegend=False, font=dict(family=FONT))

    tenure_hist = px.histogram(telco, x="tenure", color="Churn", nbins=30, barmode="overlay", opacity=0.7,
                                color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN})
    tenure_hist.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, font=dict(family=FONT),
                               legend=dict(orientation="h", y=-0.2))

    contract_dist = px.histogram(telco, x="Contract", color="Churn", barmode="group",
                                  color_discrete_map={"Yes": CHURN_RED, "No": RETAIN_GREEN})
    contract_dist.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, font=dict(family=FONT),
                                 legend=dict(orientation="h", y=-0.2))

    scatter_5g = px.scatter(phones, x="price", y="avg_rating", color="is_5G", opacity=0.5,
                             color_discrete_map={"5G": SELECT_BLUE, "No 5G": "#B0B0B0"})
    scatter_5g.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=280, font=dict(family=FONT),
                              legend=dict(orientation="h", y=-0.2))

    return html.Div([
        section_header("bi-clipboard2-data-fill", "Hypothesis Testing Summary (Audited)"),
        html.Div(stat_test_table(_rows()), style={"marginBottom": "20px"}),
        section_header("bi-bar-chart-line-fill", "Visual Evidence"),
        dbc.Row([
            chart_card("bi-cash-stack", "Monthly Charges by Churn (boxplot)", dcc.Graph(figure=mc_box, config={"displayModeBar": False}), width=6),
            chart_card("bi-bar-chart-steps", "Tenure Distribution by Churn (histogram)", dcc.Graph(figure=tenure_hist, config={"displayModeBar": False}), width=6),
        ]),
        dbc.Row([
            chart_card("bi-file-earmark-text", "Contract Type by Churn Count", dcc.Graph(figure=contract_dist, config={"displayModeBar": False}), width=6),
            chart_card("bi-broadcast", "Smartphone Price vs. Rating by 5G", dcc.Graph(figure=scatter_5g, config={"displayModeBar": False}), width=6),
        ]),
        info_box("bi-info-circle-fill", "Statistical vs. Practical Significance", html.Div([
            html.P("A very small p-value only tells us an observed difference is unlikely to be due to random "
                   "chance — it says nothing about how large or business-relevant that difference is.", style={"marginBottom": "6px"}),
            html.P("With large samples (e.g. the 100,000-row Telecom Usage dataset), even tiny, practically "
                   "unimportant differences become statistically significant. Conversely, with small samples a "
                   "real and important effect can fail to reach significance. Always read the effect size "
                   "(mean difference, correlation strength, odds ratio) alongside the p-value before acting on it."),
        ])),
    ])
