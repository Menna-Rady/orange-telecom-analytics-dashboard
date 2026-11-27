# =====================================================================
# pages/page9_insights.py — Insights (with traceability table)
# =====================================================================
import pandas as pd
from dash import html

from components import insight_card, data_table, section_header
from calculations import TELCO, TELECOM, PHONES


INSIGHTS = [
    dict(finding="Month-to-month customers churn at 42.71% vs. 2.83% for two-year contracts.",
         insight="Contract length has the largest churn gap among the contract groups we tested.",
         meaning="Every customer still on a flexible, no-commitment plan is a high-risk revenue exposure.",
         evidence="χ² = 1184.60, p < 0.001 (Page 5); Churn Rate by Contract chart (Page 1/2).",
         recommendation="Prioritize contract-upgrade incentives for month-to-month customers, especially in their first 12 months."),
    dict(finding="Churned customers have a median tenure of only 10 months vs. 38 for retained customers.",
         insight="Churn risk is heavily front-loaded in the customer lifecycle.",
         meaning="The first year is the highest-risk, highest-leverage window for retention spend.",
         evidence="Welch t-test on tenure: t = -34.82, p < 0.001; Tenure descriptive table (Page 6).",
         recommendation="Introduce a structured 0-12 month onboarding/loyalty journey with milestone check-ins."),
    dict(finding="Churners pay $74.44/month on average vs. $61.27 for retained customers.",
         insight="Higher bills are associated with churn in the raw comparison; the tenure-adjusted coefficient goes the other way.",
         meaning="Bill-shock or perceived value-for-money is a plausible churn driver, but this is an association, not proof of cause.",
         evidence="Welch t-test on MonthlyCharges: t = 18.41, p < 0.001 (Page 5/6).",
         recommendation="Proactively review pricing/bundle fit for customers whose bill has risen sharply, before they reach a decision point."),
    dict(finding="In the independent 100,000-row Telecom Usage dataset, retained customers average 6.09 dropped calls versus 5.82 for churners.",
         insight="The difference is statistically detectable but small, and it runs opposite to the intuitive service-quality story.",
         meaning="Network quality can still be tested as a supporting factor, but this result does not make it a primary churn driver.",
         evidence="Welch t-test: t = -4.83 (churned minus retained), p ≈ 1.4e-06 (Page 3/5). Effect size is modest — see practical-significance note.",
         recommendation="Pilot network-quality investment in areas with above-average drop rates and measure it against a control group."),
    dict(finding="5G-capable smartphones are significantly pricier than non-5G models (56.0% of the catalogue is now 5G).",
         insight="The device market has already tipped toward 5G as the mainstream standard, at a price premium.",
         meaning="Bundling 5G devices with plan upgrades is a viable upsell lever, not a niche one.",
         evidence="Welch t-test: t = 9.77, p < 0.001; 5G share = 56.0% (Page 4/5).",
         recommendation="Pair 5G device financing offers with plan-upgrade campaigns for customers still on non-5G devices/plans."),
    dict(finding="Price explains relatively little of a smartphone's rating (r = 0.284).",
         insight="Customers do not simply rate expensive phones higher — perceived quality is multi-factor.",
         meaning="A device-recommendation strategy built purely on price tier is likely to underperform.",
         evidence="Pearson correlation r = 0.284 (Page 4/5).",
         recommendation="When recommending devices to customers, weight rating, camera, and battery alongside price rather than price alone."),
    dict(finding="A logistic regression churn-propensity model reaches AUC = 0.844 with 78.8% recall.",
         insight="Churn is substantially predictable from account/contract/service attributes available today.",
         meaning="A scoring model could realistically flag most at-risk customers ahead of time.",
         evidence="Model metrics: Accuracy 75.3%, Precision 52.3%, Recall 78.8%, F1 0.629, AUC 0.844 (Page 7).",
         recommendation="Pilot the model to rank customers by churn risk and route the top decile to a proactive retention workflow."),
]

TRACE_ROWS = [
    {"Insight ID": "INS-01", "Insight": "Contract length drives churn", "Dataset": "Telco Churn",
     "Columns": "Contract, Churn", "Visual": "Bar chart (Page 1/2)", "Calculation / Measure": "Churn rate by group",
     "Statistical Method": "Chi-square", "Result": "χ²=1184.60, p<0.001", "Business Meaning": "Flexible plans = high churn risk",
     "Recommendation": "Contract-upgrade incentives"},
    {"Insight ID": "INS-02", "Insight": "Churn is early-lifecycle", "Dataset": "Telco Churn",
     "Columns": "tenure, Churn", "Visual": "Histogram / boxplot (Page 2/5)", "Calculation / Measure": "Mean/median tenure by group",
     "Statistical Method": "Welch t-test", "Result": "t=-34.82, p<0.001", "Business Meaning": "First-year risk window",
     "Recommendation": "0-12 month onboarding journey"},
    {"Insight ID": "INS-03", "Insight": "Higher bills, higher churn", "Dataset": "Telco Churn",
     "Columns": "MonthlyCharges, Churn", "Visual": "Boxplot (Page 2/5)", "Calculation / Measure": "Mean MonthlyCharges by group",
     "Statistical Method": "Welch t-test", "Result": "t=18.41, p<0.001", "Business Meaning": "Bill-shock churn risk",
     "Recommendation": "Proactive bill/bundle review"},
    {"Insight ID": "INS-04", "Insight": "Small dropped-call gap, opposite direction to intuition", "Dataset": "Telecom Usage",
     "Columns": "drop_vce_Mean, churn", "Visual": "Boxplot (Page 3)", "Calculation / Measure": "Mean dropped calls by group",
     "Statistical Method": "Welch t-test", "Result": "t=-4.83, p≈1.4e-06", "Business Meaning": "Supporting, not primary; 6.09 retained vs 5.82 churned",
     "Recommendation": "Measured network-quality pilot"},
    {"Insight ID": "INS-05", "Insight": "5G phones command a price premium", "Dataset": "Smartphones",
     "Columns": "price, 5G_or_not", "Visual": "Boxplot (Page 4)", "Calculation / Measure": "Mean price by 5G group",
     "Statistical Method": "Welch t-test", "Result": "t=9.77, p<0.001", "Business Meaning": "5G upsell opportunity",
     "Recommendation": "Bundle 5G device financing with upgrades"},
    {"Insight ID": "INS-06", "Insight": "Price weakly predicts rating", "Dataset": "Smartphones",
     "Columns": "price, avg_rating", "Visual": "Scatter (Page 4/5)", "Calculation / Measure": "Pearson correlation",
     "Statistical Method": "Correlation", "Result": "r=0.284", "Business Meaning": "Recommend on multiple attributes, not price alone",
     "Recommendation": "Multi-factor device recommendation logic"},
    {"Insight ID": "INS-07", "Insight": "Churn is predictable in advance", "Dataset": "Telco Churn",
     "Columns": "All model features", "Visual": "Confusion matrix / driver chart (Page 7)", "Calculation / Measure": "Model metrics",
     "Statistical Method": "Logistic Regression", "Result": "AUC=0.844, Recall=78.8%", "Business Meaning": "Proactive targeting is feasible",
     "Recommendation": "Pilot churn-risk scoring workflow"},
]


def layout():
    trace_df = pd.DataFrame(TRACE_ROWS)
    return html.Div([
        section_header("bi-lightbulb-fill", "Validated Insights"),
        html.Div([insight_card(**i) for i in INSIGHTS]),
        section_header("bi-diagram-3-fill", "Insight Traceability"),
        html.Div(data_table(trace_df, page_size=7), style={"marginBottom": "16px"}),
    ])
