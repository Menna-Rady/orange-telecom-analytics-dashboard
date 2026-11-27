# =====================================================================
# pages/page6_calculations.py — Analytical Workings / Calculations
# Shows HOW each headline number was derived, plus descriptive-stats
# tables (mean/median/min/max/std) for the key variables.
# =====================================================================
import pandas as pd
from dash import html
import dash_bootstrap_components as dbc

from components import calc_step, data_table, section_header
from calculations import TELCO, TELECOM, PHONES


def _desc_row(metric, group, d, interpretation):
    return {
        "Metric": metric, "Group": group,
        "Mean": f"{d['mean']:.2f}", "Median": f"{d['median']:.2f}",
        "Min": f"{d['min']:.2f}", "Max": f"{d['max']:.2f}", "Std": f"{d['std']:.2f}",
        "Interpretation": interpretation,
    }


def layout():
    rows = [
        _desc_row("MonthlyCharges", "Churned", TELCO["monthlycharges_by_churn"]["Yes"],
                   "Higher spend, higher churn risk."),
        _desc_row("MonthlyCharges", "Retained", TELCO["monthlycharges_by_churn"]["No"],
                   "Baseline spend for stable customers."),
        _desc_row("TotalCharges", "Churned", TELCO["totalcharges_by_churn"]["Yes"],
                   "Lower cumulative spend — consistent with short tenure."),
        _desc_row("TotalCharges", "Retained", TELCO["totalcharges_by_churn"]["No"],
                   "Higher cumulative spend — long relationship."),
        _desc_row("Tenure (months)", "Churned", TELCO["tenure_by_churn"]["Yes"],
                   "Median tenure of only 10 months — churn hits new customers hardest."),
        _desc_row("Tenure (months)", "Retained", TELCO["tenure_by_churn"]["No"],
                   "Long-tenured base is comparatively stable."),
        _desc_row("Smartphone Price (₹)", "All phones", PHONES["price_desc"],
                   "Wide spread — budget to flagship range."),
        _desc_row("Smartphone Rating (/10)", "All phones", PHONES["rating_desc"],
                   "Ratings cluster in a fairly narrow high band."),
        _desc_row("Dropped Calls (mean)", "Churned", TELECOM["dropped_calls_by_churn"]["Yes (Churned)"],
                   "Slightly more dropped calls among churners."),
        _desc_row("Dropped Calls (mean)", "Retained", TELECOM["dropped_calls_by_churn"]["No (Retained)"],
                   "Baseline dropped-call experience for retained customers."),
    ]
    desc_df = pd.DataFrame(rows)[["Metric", "Group", "Mean", "Median", "Min", "Max", "Std", "Interpretation"]]

    return html.Div([
        section_header("bi-calculator-fill", "How the Headline Numbers Were Derived"),

        calc_step(
            "Overall Churn Rate", "Numerator — Churned customers", f"{TELCO['churned']:,}",
            "Denominator — Total customers", f"{TELCO['total']:,}",
            f"{TELCO['churned']:,} / {TELCO['total']:,}", f"{TELCO['churn_rate']*100:.2f}%",
            "About 1 in 4 Orange customers in this dataset churns — a material revenue-at-risk figure that "
            "justifies investment in retention programs.",
        ),
        calc_step(
            "Average Monthly Charges", "Numerator — Sum of MonthlyCharges", f"${(TELCO['avg_monthly_charges']*TELCO['total']):,.0f}",
            "Denominator — Total customers", f"{TELCO['total']:,}",
            "Sum(MonthlyCharges) / n", f"${TELCO['avg_monthly_charges']:.2f}",
            "The average customer generates about $65/month — the baseline against which retention-offer ROI should be judged.",
        ),
        calc_step(
            "Churn Rate — Month-to-Month Contracts", "Numerator — Month-to-month churners",
            f"{int(TELCO['chi2_contract_churn']['table'].loc['Month-to-month', 'Yes']):,}",
            "Denominator — All month-to-month customers",
            f"{int(TELCO['chi2_contract_churn']['table'].loc['Month-to-month'].sum()):,}",
            "Churners / All in group", f"{TELCO['by_contract']['Month-to-month']:.2f}%",
            "Month-to-month customers churn roughly 15x more often than two-year contract customers — the single "
            "biggest structural lever available (see Page 5 chi-square test).",
        ),
        calc_step(
            "Smartphone 5G Share", "Numerator — 5G-capable phones", f"{int((PHONES['share_5g'])*PHONES['total'])}",
            "Denominator — All phones in catalogue", f"{PHONES['total']:,}",
            "5G phones / Total phones", f"{PHONES['share_5g']*100:.1f}%",
            "5G has crossed the halfway point of the catalogue — a signal the market has substantially shifted "
            "toward 5G-capable devices.",
        ),
        calc_step(
            "Telecom Usage Churn Rate (100k dataset)", "Numerator — Churned customers", f"{int(TELECOM['churn_rate']*TELECOM['total']):,}",
            "Denominator — Total customers", f"{TELECOM['total']:,}",
            "Churned / Total", f"{TELECOM['churn_rate']*100:.2f}%",
            "This independent usage dataset shows a much higher churn rate than the Telco Churn dataset — the two "
            "are different populations/definitions and are intentionally NOT blended into one number.",
        ),

        section_header("bi-table", "Descriptive Statistics — Key Variables"),
        html.Div(data_table(desc_df, page_size=10), style={"marginBottom": "16px"}),

        section_header("bi-journal-text", "Worked Example — Logistic Regression Confusion Matrix Reconciliation"),
        html.Div([
            html.P("The model's four headline metrics all reconcile against one internally consistent confusion "
                   "matrix on the 1,409-row (20%) holdout test set:"),
            html.Ul([
                html.Li("TP = 295, FN = 79, FP = 269, TN = 766"),
                html.Li("Accuracy = (TP+TN) / n = (295+766) / 1409 = 75.30%"),
                html.Li("Precision = TP / (TP+FP) = 295 / 564 = 52.30%"),
                html.Li("Recall = TP / (TP+FN) = 295 / 374 = 78.88%"),
                html.Li("F1 = 2·Precision·Recall / (Precision+Recall) = 0.629"),
            ]),
            html.P("See Page 7 for the full predictive-model page.", style={"color": "#8A8B8D", "fontSize": "11px"}),
        ], style={"fontSize": "12px", "backgroundColor": "#FFFFFF", "border": "1px solid #E0E0E0",
                  "borderRadius": "8px", "padding": "14px 18px", "marginBottom": "16px"}),
    ])
