# =====================================================================
# pages/page11_defense.py — Project Defense (interview/technical Q&A prep)
# =====================================================================
from dash import html
import dash_bootstrap_components as dbc

from components import section_header, info_box, qa_item


def bullet_section(icon, title, items):
    return info_box(icon, title, html.Ul([html.Li(i) for i in items]))


def layout():
    return html.Div([
        section_header("bi-briefcase-fill", "Project Defense"),

        bullet_section("bi-question-diamond-fill", "Business Problem", [
            "Customer churn erodes recurring revenue; understanding who churns, why, and how predictable it is "
            "lets the business intervene before customers leave, rather than after.",
            "The project also profiles the smartphone catalogue (pricing, 5G adoption) to support device/upsell strategy.",
        ]),
        bullet_section("bi-database-fill", "Data Sources", [
            "Telco Customer Churn — 7,043 rows, account/contract/service attributes + churn flag.",
            "Telecom Customer / Usage — 100,000 rows, usage, revenue, and service-quality metrics + churn flag.",
            "Smartphones — 980 rows, device specs, price, rating, 5G availability.",
        ]),
        bullet_section("bi-clipboard2-check-fill", "Data Quality & Cleaning", [
            "TotalCharges in the Telco dataset contained blank strings for zero-tenure customers — coerced to numeric and cleaned (TotalCharges_clean).",
            "Derived fields added: TenureGroup, CustomerValueSegment, NumAddOnServices, AvgMonthlySpend.",
            "Telecom Usage dataset: missing-value overview available on the EDA page; equipment age and dropped/blocked-call fields validated for range.",
            "Smartphone dataset: cleaned processor/OS/battery fields (_clean suffix columns) and derived PriceSegment / ValueForMoneyScore.",
        ]),
        bullet_section("bi-gear-fill", "Feature Engineering", [
            "Telco: TenureGroup (lifecycle buckets), CustomerValueSegment (spend-based tiering), NumAddOnServices.",
            "Smartphones: PriceSegment, is_5G flag, ValueForMoneyScore composite.",
            "Predictive model: one-hot encoding of categorical service/contract/payment fields, standardization of numeric features.",
        ]),
        bullet_section("bi-diagram-3", "Data Modeling & Why Datasets Were NOT Joined", [
            "The three datasets have no shared, valid key — Telco Churn uses customerID, Telecom Usage uses a "
            "separate Customer_ID space from a different population, and Smartphones is a device catalogue with no customer linkage at all.",
            "Forcing a join (e.g. by row order or a fabricated key) would create false relationships and invalidate every downstream statistic — so they are kept as three independent analytical domains connected only through the shared business narrative (churn + device strategy).",
        ]),
        bullet_section("bi-search", "EDA", [
            "Univariate distributions (tenure, charges, price, usage) and missing-value checks per dataset.",
            "Bivariate views: churn by contract/tenure/payment/segment; price by brand/5G/rating; usage by churn.",
            "Interactive EDA page lets the variables and chart type be changed live per dataset.",
        ]),
        bullet_section("bi-clipboard2-data", "Statistical Testing", [
            "Welch's t-test used (not Student's) wherever comparing two independent groups with potentially unequal variances/sizes — MonthlyCharges, Tenure, Dropped Calls, Smartphone Price by 5G.",
            "Chi-square test of independence for the categorical Contract × Churn relationship.",
            "Pearson correlation for the continuous Price ↔ Rating relationship.",
        ]),
        bullet_section("bi-cpu", "Predictive Modeling", [
            "Logistic Regression chosen for interpretability (coefficients map directly to churn direction/strength) and because churn is a binary outcome with a strong linear-in-log-odds signal from tenure/contract/charges.",
            "Accuracy 75.3%, Precision 52.3%, Recall 78.8%, F1 0.629, AUC 0.844 — recall prioritized because missed churners are typically costlier than a wasted retention offer.",
        ]),
        bullet_section("bi-lightbulb", "Insights & Recommendations", [
            "Every insight on Page 9 traces to a specific dataset, column, chart, and statistical result — see the traceability table.",
            "Recommendations on Page 10 are tiered by priority and evidence strength, and explicitly avoid causal claims.",
        ]),
        bullet_section("bi-flag-fill", "Limitations", [
            "Public benchmark datasets, not live Orange operational data — absolute numbers should not be read as Orange's real churn rate.",
            "No transactional/recharge history exists in any dataset, so RFM segmentation was evaluated and correctly excluded rather than fabricated.",
            "The three datasets cannot be cross-validated against each other because they don't share a key — findings from each stand independently.",
            "The logistic regression model is linear-in-log-odds; it will miss non-linear or interaction effects a tree-based model might capture.",
        ]),
        bullet_section("bi-rocket-takeoff", "Future Work", [
            "Acquire a transactional/recharge dataset to properly support RFM and lifetime-value modeling.",
            "Test tree-based models (Random Forest, XGBoost) and compare AUC/recall against the logistic-regression baseline.",
            "If a shared customer key becomes available, validate whether usage-quality issues and churn drivers replicate across the Telco and Telecom Usage populations.",
        ]),

        section_header("bi-mic-fill", "Questions You May Be Asked"),
        qa_item("Why did you use a Welch t-test instead of a standard Student's t-test?",
                "Welch's t-test doesn't assume the two groups have equal variance or equal sample size, which is safer "
                "by default — here, churned and retained customers have both different group sizes and different "
                "variances (e.g. tenure spread differs a lot between the two groups), so Welch's version gives more reliable p-values."),
        qa_item("Why not RFM (Recency, Frequency, Monetary) segmentation?",
                "RFM needs transactional or recharge-history data — individual purchase/recharge events over time. "
                "None of the three datasets contain that; they're snapshot/aggregate tables. Building RFM anyway would "
                "mean fabricating a time series that doesn't exist, so it was evaluated and correctly excluded."),
        qa_item("Why didn't you join the three datasets together?",
                "None of them share a valid, verifiable key. Telco Churn's customerID, Telecom Usage's Customer_ID, "
                "and the Smartphone catalogue's model rows come from unrelated populations. Joining on row order or a "
                "synthetic key would fabricate relationships between unrelated customers and invalidate every statistic computed on the joined table."),
        qa_item("What is class imbalance, and does it matter here?",
                "It's when one outcome class (e.g. 'churned') is much rarer than the other. The Telco dataset is "
                "moderately imbalanced (~26.5% churn); the model uses class weighting so it isn't biased toward always predicting 'no churn.'"),
        qa_item("What is statistical significance?",
                "The probability (p-value) of seeing a difference this large (or larger) if there were actually no real "
                "difference in the population. A small p-value (e.g. < 0.05) means the observed difference is unlikely to be pure chance."),
        qa_item("What is practical significance, and how is it different?",
                "It's whether the size of the effect actually matters for the business, regardless of whether it's "
                "statistically significant. With 100,000 rows, even a tiny, practically irrelevant difference can be statistically significant — see Page 3/5."),
        qa_item("Why Logistic Regression instead of a more complex model?",
                "It's interpretable — each coefficient shows the direction and relative strength of a feature's effect on churn "
                "in log-odds terms, which matters for a business audience that needs to trust and act on the model, not just get a score."),
        qa_item("What does AUC mean?",
                "Area Under the ROC Curve — the probability that the model ranks a randomly chosen churner as higher-risk "
                "than a randomly chosen non-churner. 0.844 means strong, well-above-random discriminative ability."),
        qa_item("What is correlation vs. causation?",
                "Correlation means two variables move together; causation means one actually causes the other to change. "
                "None of the tests in this project prove causation — e.g. higher monthly charges are associated with churn, "
                "but that doesn't prove lowering the bill would prevent the churn. Recommendations are labeled accordingly."),
        qa_item("Why are the three datasets analyzed separately instead of as one churn story?",
                "Because they represent different populations and grains of data with no shared key. Treating them as one "
                "story would mean silently assuming Telco Churn customers and Telecom Usage customers are the same people, "
                "which cannot be verified and would undermine the validity of every combined statistic."),
    ])
