# =====================================================================
# pages/page10_recommendations.py — Recommendations (from validated evidence)
# =====================================================================
from dash import html
import dash_bootstrap_components as dbc

from theme import ORANGE, CHURN_RED, RETAIN_GREEN, SELECT_BLUE, CARD_BORDER
from components import section_header, info_box


def rec_card(problem, evidence, action, impact, priority, reason):
    color = {"High": CHURN_RED, "Medium": ORANGE, "Low": SELECT_BLUE}[priority]
    return dbc.Card(
        dbc.CardBody([
            html.Div([
                html.Span(f"{priority} Priority", style={
                    "backgroundColor": color, "color": "white", "borderRadius": "12px",
                    "padding": "3px 10px", "fontSize": "10px", "fontWeight": "700", "marginBottom": "8px",
                    "display": "inline-block",
                }),
            ]),
            html.Div([html.B("Problem: "), problem], style={"fontSize": "12px", "marginTop": "6px"}),
            html.Div([html.B("Evidence: "), evidence], style={"fontSize": "12px", "color": "#58595B", "marginTop": "4px"}),
            html.Div([html.B("Recommended Action: "), action], style={"fontSize": "12px", "marginTop": "4px"}),
            html.Div([html.B("Expected Business Impact: "), impact], style={"fontSize": "12px", "color": RETAIN_GREEN, "marginTop": "4px"}),
            html.Div([html.B("Reason: "), reason], style={"fontSize": "11px", "color": "#8A8B8D", "marginTop": "4px"}),
        ]),
        style={"border": f"1px solid {CARD_BORDER}", "borderRadius": "8px", "marginBottom": "12px", "borderLeft": f"4px solid {color}"},
    )


HIGH = [
    dict(problem="Month-to-month customers churn at 42.71%, ~15x the two-year-contract rate.",
         evidence="χ² = 1184.60, p < 0.001 (Contract × Churn).",
         action="Launch a targeted contract-upgrade campaign (discount or perk for switching to 1-/2-year plans), "
                "prioritized by customer value segment.",
         impact="Directly addresses the largest contract-related churn gap in the data.",
         priority="High", reason="Largest churn gap among the contract groups tested; no effect-size ranking is claimed."),
    dict(problem="Churn is concentrated in the first 12 months of tenure (median churner tenure = 10 months).",
         evidence="Welch t-test on tenure: t = -34.82, p < 0.001.",
         action="Build a structured onboarding journey with proactive check-ins at 30/90/180 days for new customers.",
         impact="Reduces early-life churn, which is the largest single tenure-based risk pool.",
         priority="High", reason="Statistically clear tenure difference; addresses the highest-volume risk window."),
]
MEDIUM = [
    dict(problem="Churners pay significantly higher monthly bills than retained customers.",
         evidence="Welch t-test on MonthlyCharges: t = 18.41, p < 0.001.",
         action="Flag customers with a recent, sharp bill increase for a proactive value/bundle review call.",
         impact="Can pre-empt bill-shock-driven churn before the customer decides to leave.",
         priority="Medium", reason="Statistically strong, but correlational — high bills may reflect usage that is itself valuable to retain."),
    dict(problem="In the independent Telecom Usage dataset, retained customers average slightly more dropped calls "
                 "than churners (6.09 vs. 5.82) — the opposite of the intuitive direction.",
         evidence="Welch t-test: t = -4.83 (churned minus retained), p ≈ 1.4e-06 (large sample; modest effect size).",
         action="Pilot network-quality investment in areas with above-average drop rates and measure the result "
                "against a control group, rather than treating it as a primary retention lever.",
         impact="Can inform service-quality decisions alongside contract/tenure interventions; the evidence here is supporting.",
         priority="Medium", reason="Statistically significant but practically modest, and opposite to the intuitive direction — supporting evidence, not the primary lever."),
    dict(problem="A validated churn-propensity model (AUC 0.844, recall 78.8%) is not yet operationalized.",
         evidence="Logistic Regression results, Page 7.",
         action="Pilot a monthly churn-risk score to route the highest-risk decile to the retention team.",
         impact="Converts a reactive process into a proactive, ranked-outreach workflow.",
         priority="Medium", reason="High potential impact but requires operational integration before rollout."),
]
LOW = [
    dict(problem="5G smartphones carry a significant price premium and now make up 56% of the catalogue.",
         evidence="Welch t-test: t = 9.77, p < 0.001; 5G share = 56.0%.",
         action="Bundle 5G device financing with plan-upgrade offers for customers still on non-5G devices.",
         impact="Incremental upsell revenue; supports the broader plan-upgrade push.",
         priority="Low", reason="Device-catalogue insight rather than a direct churn lever — supports cross-sell, not retention directly."),
    dict(problem="Smartphone price only weakly predicts customer rating (r = 0.284).",
         evidence="Pearson correlation, Page 4/5.",
         action="Use a multi-factor recommendation logic (rating, camera, battery, price) in any device-advisory tool.",
         impact="Improves recommendation relevance; indirect effect on satisfaction/retention.",
         priority="Low", reason="Weak correlation and no direct churn linkage established in this dataset."),
]


def layout():
    return html.Div([
        info_box("bi-shield-exclamation", "A note on causation",
                 "Every recommendation below is grounded in a statistically validated association, not a proven "
                 "causal mechanism. None of the underlying tests (t-tests, chi-square, correlation) establish that "
                 "changing the input variable will change churn — they establish that the two move together. "
                 "Recommended actions should be piloted and measured, not assumed to work."),
        section_header("bi-exclamation-octagon-fill", "High Priority"),
        html.Div([rec_card(**r) for r in HIGH]),
        section_header("bi-dash-circle-fill", "Medium Priority"),
        html.Div([rec_card(**r) for r in MEDIUM]),
        section_header("bi-circle", "Low Priority"),
        html.Div([rec_card(**r) for r in LOW]),
    ])
