<div align="center">
<h1>Orange Smart Telecom & Device Analytics Dashboard</h1>
<p><em>Churn · Usage · Devices · Statistics · RAG in n8n</em></p>
</div>

<p align="center"><img src="media/intro.gif" width="100%"></p>

<p align="center">
<img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/Plotly%20Dash-2.x-FF7900?logo=plotly&logoColor=white" alt="Plotly Dash">
<img src="https://img.shields.io/badge/n8n-RAG%20workflows-EA4B71?logo=n8n&logoColor=white" alt="n8n">
<img src="https://img.shields.io/badge/Qdrant-vector%20DB-DC244C" alt="Qdrant">
<img src="https://img.shields.io/badge/Dashboard-11%20pages-FF7900" alt="11 pages">
<img src="https://img.shields.io/badge/License-MIT-2E8B57" alt="MIT">
</p>

---

## 1. The Problem and the Answer

A telecom company is losing customers and needs to know who leaves, why they leave, and what to do first. This 11-page Plotly Dash application turns three separate public datasets into a ranked, evidence-backed answer instead of a set of disconnected charts.

### Key findings

| Finding | Evidence |
| --- | --- |
| Overall churn: **26.54%** | 1,869 of 7,043 customers left. |
| Month-to-month **42.71%** vs two-year **2.83%** | 1,655 of 3,875 month-to-month customers churned. |
| Churn in the first 12 months: **47.4%** | Tenure-group breakdown of the Telco dataset. |
| High-value **34.24%** vs low-value **16.06%** | Customer value segment breakdown. |
| Dropped calls: significant but small | Churners average **5.82** dropped calls vs **6.09** for retained customers. |
| Model discrimination: **AUC 0.844** | Fixed Logistic Regression result on 1,409 test rows. |

### What the company should do

1. **High priority.** Launch a targeted contract-upgrade campaign (discount or perk for switching to 1-/2-year plans), prioritized by customer value segment.
2. **High priority.** Build a structured onboarding journey with proactive check-ins at 30/90/180 days for new customers.
3. **Medium priority.** Flag customers with a recent, sharp bill increase for a proactive value/bundle review call.
4. **Medium priority.** Pilot network-quality investment in areas with above-average drop rates and measure the result against a control group, rather than treating it as a primary retention lever.
5. **Medium priority.** Pilot a monthly churn-risk score to route the highest-risk decile to the retention team.

Unofficial portfolio project built on public datasets; not affiliated with Orange.

## 2. The three business questions

The app answers three questions that happen to sit near each other in the telecom domain but are analysed separately:

- **Telco churn — who leaves?** The `Fact_TelcoChurn.csv` extract has **7,043** customers and **1,869** churned customers, a **26.54%** churn rate. The headline gap is **42.71%** churn on month-to-month contracts versus **2.83%** on two-year contracts.
- **Telecom usage — what does service quality look like?** The `Fact_TelecomCustomer.csv` extract has **100,000** rows with a **49.56%** churn flag, average revenue of **57.91** source units, average usage of **484** minutes and an average equipment age of **1.1** years.
- **Smartphones — how does the catalogue look?** The `Dim_Smartphones.csv` catalogue has **980** models, a **56.02%** 5G share and a price–rating correlation of **0.2835**.

These datasets have different grains and different ID spaces. They are never joined, and no cross-dataset claim is made.

## 3. Run the dashboard locally

> The raw CSVs are not committed because redistribution rights could not be verified. [`data/README.md`](data/README.md) explains where to obtain them and what columns are expected.

```bash
git clone https://github.com/Menna-Rady/orange-telecom-analytics-dashboard.git
cd orange-telecom-analytics-dashboard
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Place Fact_TelcoChurn.csv, Fact_TelecomCustomer.csv and Dim_Smartphones.csv in data/
python app.py
```

Open **http://127.0.0.1:8050**. A healthy start prints four validation lines:

```text
[validation] Telco rows: computed=7043 expected=7043 -> OK
[validation] Telco churned: computed=1869 expected=1869 -> OK
[validation] Telecom rows: computed=100000 expected=100000 -> OK
[validation] Smartphone rows: computed=980 expected=980 -> OK
```

The app runs with `debug=False`. It needs the three CSVs at startup and internet access for the Bootstrap Icons stylesheet; it needs no database, API key or trained model file.

## 4. Data cleaning and provenance

The cleaning decisions are documented in [`data/README.md`](data/README.md). The derived columns are already present in the supplied local CSVs; the running app reads them and adds only `ChurnLabel` for readable chart labels.

- **Telco:** `TotalCharges` arrived as text with **11** blank strings. It was coerced to numeric and the blanks were filled with `0`, so no rows were lost. `SeniorCitizen` was mapped from `0/1` to `No/Yes`; tenure was bucketed into readable groups; add-on counts feed `CustomerValueSegment`; and a spend-per-tenure field was derived with a divide-by-zero guard.
- **Smartphones:** messy specification text was standardized into `_clean` columns, price was bucketed, `5G_or_not` was turned into a boolean flag, and a value-for-money score was derived from rating and spec information.
- **Telecom:** the raw `1/0` churn flag is relabelled `Yes/No` for display only. No statistic depends on that relabel.

The four startup validation lines guard the row and churn counts. They do not guarantee that a different download with the same filename will produce identical figures, so use the named source files described in `data/README.md`.

## 5. Walkthrough: churn analysis (Pages 1–2)

### Page 1 - Executive Overview

<p align="center"><img src="docs/screenshots/page01_executive-overview.png" width="100%" alt="Executive Overview"></p>

**What you see.** Five KPI cards show 7,043 customers, 1,869 churned, 26.54% churn, $64.76 average monthly charges and 32.4 months average tenure. A donut splits retained and churned customers, and a bar chart ranks churn by contract type.

**Why this chart.** KPI cards give the headline in one glance, while the donut fits a simple stayed-or-left split. Horizontal bars make it easy to compare the three contract types by rate.

**What it tells us.** Churn affects 26.54% of customers, but the risk is uneven: 2.83% on two-year contracts, 11.27% on one-year and 42.71% on month-to-month. In the month-to-month group, 1,655 of 3,875 customers churned.

**So what?** Contract length is the cheapest lever in this dataset, so Page 10 puts a targeted contract-upgrade campaign first among the High-priority actions. Prioritize by customer value segment rather than treating every month-to-month customer the same.

### Page 2 - Customer & Churn Analysis

<p align="center"><img src="docs/screenshots/page02_customer-churn.png" width="100%" alt="Customer and Churn Analysis"></p>

**What you see.** Churn-rate bars cover tenure group, internet service, payment method and value segment, supported by boxplots and a histogram for monthly charges and tenure. The charts use the same filtered Telco selection as Page 1.

**Why this chart.** Bars compare rates between groups, while boxplots show the full spread for churners and retained customers instead of only averages. The histogram shows how tenure is distributed across the customer base.

**What it tells us.** Churn is front-loaded at 47.4% in the first 12 months, highest for fiber customers at 41.9% and electronic-check payers at 45.3%. Churners pay more ($74.44 vs $61.27) and stay shorter (17.98 vs 37.57 months); high-value customers churn at 34.24% versus 16.06% for low-value customers.

**So what?** Start with a first-year onboarding journey and a contract-upgrade push, as Page 10 marks both High priority. Churners pay more per month ($74.44 vs $61.27) and fiber customers churn at 41.9%, so use high monthly charges and fiber service as targeting signals and pilot the Page 10 bill review before assuming either causes churn.

## 6. Walkthrough: usage and devices (Pages 3–4)

### Page 3 - Telecom Usage & Quality

<p align="center"><img src="docs/screenshots/page03_telecom-usage.png" width="100%" alt="Telecom Usage and Service Quality"></p>

**What you see.** KPIs for the independent 100,000-row usage dataset show 49.56% churn, 57.91 average revenue, 484 average minutes, 5.96 dropped calls and 1.1 years equipment age. Charts cover revenue, call quality and customer value segments.

**Why this chart.** Bars by segment show whether churn differs between value groups, while distribution charts reveal the shape of dropped and blocked calls. This page uses its own segment dropdown because the Telco sidebar filters cannot apply to a different dataset.

**What it tells us.** Churn is almost identical across segments at 49.3%, 50.3% and 49.1%. Churners average 5.82 dropped calls versus 6.09 for retained customers; the difference is statistically significant with t = -4.83 but small and in the opposite direction from the intuitive story.

**So what?** Do not assume that fixing dropped calls alone will cut churn. Page 10 makes network-quality work a controlled pilot with a control group, not a primary retention lever.

### Page 4 - Smartphone Analytics

<p align="center"><img src="docs/screenshots/page04_smartphones.png" width="100%" alt="Smartphone Analytics"></p>

**What you see.** The 980-model catalogue shows price by brand, price distributions for 5G versus non-5G devices and price against rating. A local brand filter changes the charts without touching the Telco or usage datasets.

**Why this chart.** Bars rank brands by average price, boxplots compare 5G and non-5G price distributions and expose outliers, and a scatter plot is the right tool for two numeric variables. This makes price and quality easier to judge together.

**What it tells us.** 5G models make up 56.02% of the catalogue and are priced differently with Welch t = 9.77, but the price-rating correlation is only r = 0.2835. Prices are reported in source price units because the source gives no currency.

**So what?** Price is a weak proxy for quality, so Page 10 recommends multi-factor device advice using rating, camera, battery and price. It also places 5G financing with plan upgrades in the Low-priority tier as a test, not a proven retention lever.

## 7. Walkthrough: statistics, workings and model (Pages 5–7)

### Page 5 - Statistical Analysis

<p align="center"><img src="docs/screenshots/page05_statistics.png" width="100%" alt="Statistical Analysis"></p>

**What you see.** A hypothesis table lists H0, H1, the statistic, p-value, alpha 0.05, decision and interpretation for each test. Visual evidence sits below the table.

**Why this chart.** A table is the right format because every test needs several fields side by side. Pairing each row with a chart keeps the statistic connected to the pattern that produced it.

**What it tells us.** Contract versus churn (chi-square 1184.60), tenure (t = -34.82) and monthly charges (t = 18.41) are strong signals. Dropped calls and price-rating are statistically detectable but small, so a tiny p-value on 100,000 rows does not mean a big effect.

**So what?** Act first on the strongest, most direct signals and keep weaker findings as supporting evidence. That is why Page 10 ranks contract and tenure above quality and device ideas.

### Page 6 - Analytical Workings

<p align="center"><img src="docs/screenshots/page06_calculations.png" width="100%" alt="Analytical Workings"></p>

**What you see.** Worked cards show numerator, denominator, formula, result and business meaning, such as 1,869 / 7,043 = 26.54%. A descriptive statistics table and the confusion-matrix arithmetic sit below them.

**Why this chart.** Step cards work better than charts here because the goal is an audit trail anyone can follow with a calculator. The descriptive table adds the spread behind the headline averages.

**What it tells us.** Every headline number on the earlier pages can be rebuilt from raw counts, including 1,655 / 3,875 = 42.71% and 549 / 980 = 56.02%. The model section also reconciles TP 295, FP 269, FN 79 and TN 766 to accuracy 75.30%, precision 52.30%, recall 78.88% and F1 0.629 on 1,409 test rows.

**So what?** Stakeholders can challenge any number and see where it came from. That builds the trust needed before budget is committed.

### Page 7 - Predictive Model

<p align="center"><img src="docs/screenshots/page07_predictive-model.png" width="100%" alt="Predictive Model"></p>

**What you see.** Six metric cards report 75.3% accuracy, 52.3% precision, 78.8% recall, F1 0.629, AUC 0.844 and Logistic Regression. A confusion-matrix heatmap and a signed coefficient chart show errors and drivers.

**Why this chart.** The heatmap shows what kind of mistakes the model makes, while signed bars show both direction and strength for each driver. Together they explain the trade-off behind a single accuracy number.

**What it tells us.** The model catches 78.8% of churners, but only 52.3% of the customers it flags really leave. Tenure and monthly charges sit at the protective end, fiber service at the risk end, and these results come from a fixed earlier run because the app does not retrain.

**So what?** Use the score to rank customers for retention contact, which is the Page 10 risk-scoring pilot. Because precision is 52.3%, keep it as a measured pilot rather than a full rollout.

## 8. Walkthrough: exploration and decision support (Pages 8–11)

### Page 8 - Interactive EDA

<p align="center"><img src="docs/screenshots/page08_eda.png" width="100%" alt="Interactive EDA"></p>

**What you see.** Pickers choose the dataset, chart type, X and Y, with histogram, boxplot, scatter and correlation heatmap views plus a missing-value summary.

**Why this chart.** Each chart type answers a different question: histogram for one variable, boxplot for groups, scatter for two numbers and heatmap for many correlations at once. The pickers keep those choices explicit.

**What it tells us.** This is where you inspect distributions, missing values and groups before trusting any statistic. It surfaces data-quality issues that a polished KPI card can hide.

**So what?** Analysts and stakeholders can explore their own questions and spot problems before decisions are made. Treat it as preparation for the formal tests, not as a source of new claims.

### Page 9 - Insights and Traceability

<p align="center"><img src="docs/screenshots/page09_insights.png" width="100%" alt="Insights and Traceability"></p>

**What you see.** Seven insight cards repeat finding, insight, business meaning, evidence and recommendation, followed by a traceability table naming dataset, columns, visual, method and result.

**Why this chart.** A fixed card structure forces every claim to carry its evidence, and a table is the cleanest way to trace a claim back to its source. The repeated format makes comparisons quick.

**What it tells us.** The full set of findings appears in one place, each tied to its test or calculation. That includes the contract gap, the tenure pattern, the bill difference and the device results.

**So what?** Decision makers can verify a claim in seconds instead of taking it on trust. If a claim cannot be traced, it does not belong in the recommendation list.

### Page 10 - Recommendations

<p align="center"><img src="docs/screenshots/page10_recommendations.png" width="100%" alt="Recommendations"></p>

**What you see.** Seven priority-tagged cards pair each problem with evidence, action, expected impact and the reason for the priority. The opening note states that all recommendations come from associations, not proven causes.

**Why this chart.** Cards grouped by priority turn the analysis into a roadmap instead of a list of findings. The reason field explains why an idea sits in one tier rather than another.

**What it tells us.** High priority covers month-to-month conversion and a first-year onboarding journey. Medium covers a bill review, a network-quality pilot and a churn-risk score; Low covers 5G financing with plan upgrades and multi-factor device recommendations.

**So what?** The company knows what to do first and how to test it. Every action is a pilot because the tests show association, not proven cause.

### Page 11 - Project Defense

<p align="center"><img src="docs/screenshots/page11_defense.png" width="100%" alt="Project Defense"></p>

**What you see.** Structured Q&A covers the business problem, data sources, cleaning, why the datasets are not joined, testing, the model, limitations and future work.

**Why this chart.** A Q&A layout fits a page whose job is to explain decisions in words. It turns the analysis into answers a stakeholder or reviewer can follow.

**What it tells us.** The page states what was done and what was not: no RFM because no transaction history exists, and no joins because the ID spaces differ. It also explains the test choices and model trade-offs.

**So what?** The project stays defensible beyond its charts. Knowing the limits is part of presenting the work credibly.

## 9. How it is built

`app.py` is the entry point. Its central `render_page` callback has one output — the always-present `page-content` container — and rebuilds the selected tab from the active tab, the three global filters and two click stores. That design keeps callbacks from trying to write into charts that are not currently mounted.

Raw CSVs are loaded independently, metrics are computed in one dedicated module, reusable UI pieces live in their own file, and each page renders only when its tab is active. Nothing is joined, invented or silently recalculated behind the scenes. Every chart, test statistic and recommendation is traceable to a column, a formula or a clearly labelled fixed result.

| File | Role in the walkthrough |
| --- | --- |
| [`app.py`](app.py) | Layout, tabs, router callback and startup validation |
| [`data_loader.py`](data_loader.py) | Loads the three CSVs independently; adds only a display churn label |
| [`calculations.py`](calculations.py) | Computes the descriptive statistics and holds the fixed model results |
| [`components.py`](components.py) | KPI cards, chart cards, tables and explanation cards |
| [`theme.py`](theme.py) | Orange `#FF7900` on dark `#1A1A1A`, with Segoe UI typography |
| [`pages/`](pages/) | One module per tab, in the order shown in the app |
| [`assets/styles.css`](assets/styles.css) | Small layout and typography refinements |

The sidebar Contract, Internet Service and Payment Method checklists apply **only** to Pages 1 and 2. Pages 3 and 4 have their own dropdowns, and the EDA page has its own dataset and chart controls. This scoping is deliberate: a filter from one dataset must not quietly change another.

## 10. RAG in n8n: Ask Questions About Private Documents

![RAG architecture](rag-n8n/architecture.png)

<p align="center"><img src="rag-n8n/n8n-workflows.jpeg" width="100%" alt="The two workflows on the n8n canvas"></p>
<p align="center"><em>The two workflows on the n8n canvas: Add Data (left) and Retrieve data (right).</em></p>

Companies keep knowledge in documents that a general chatbot has never seen. This companion system lets someone ask a question in Telegram and get an answer grounded in the company's own Google Drive files, instead of a guess.

It is built from two n8n workflows:

- **Add Data (indexing):** new Google Drive documents are loaded, split into chunks, turned into vectors with OpenAI Embeddings and stored in a Qdrant vector database.
- **Retrieve Data (answering):** a Telegram message goes to an AI Agent (Google Gemini / OpenRouter) with Simple Memory. The agent searches Qdrant for the most relevant chunks and replies in Telegram using only what it found.

The workflow JSON files are sanitized reference workflows: placeholders replace every credential, token, chat ID, folder ID and Qdrant URL. See `rag-n8n/README.md` for the diagrams, node order and placeholder list.
