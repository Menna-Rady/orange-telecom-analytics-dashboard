<div align="center">

<h1>Orange Smart Telecom & Device Analytics</h1>

<p><em>An instructor-style walkthrough of churn, usage, device and statistics dashboards built with Plotly Dash.</em></p>

<p align="center"><img src="media/intro.gif" width="100%"></p>

<p align="center"><a href="media/intro.mp4">▶ Watch the short intro (MP4)</a></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3%2B-3776AB?logo=python&logoColor=white">
  <img alt="Plotly Dash" src="https://img.shields.io/badge/Plotly%20Dash-2.x-4B8BBE?logo=plotly&logoColor=white">
  <img alt="11 pages" src="https://img.shields.io/badge/Dashboard-11%20pages-FF7900">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green">
</p>

</div>

---

## 1. What this project teaches

This repository is a guided portfolio project: an 11-tab Plotly Dash application that turns three unrelated public datasets into a coherent business story. It is **not affiliated with Orange**; it is an unofficial exercise in building an analytics product, not a production telecom system.

The main lesson is separation of concerns. Raw CSVs are loaded independently, metrics are computed in one dedicated module, reusable UI pieces live in their own file, and each page is a small module that renders only when its tab is active. Nothing is joined, invented or silently recalculated behind the scenes.

The dashboard also teaches a less glamorous but important habit: every chart, test statistic and recommendation should be traceable to a column, a formula or a clearly labelled fixed result. You will see that pattern repeated from the first KPI card to the final interview-preparation page.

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

## 4. How the app is put together

`app.py` is the entry point. Its central `render_page` callback has one output — the always-present `page-content` container — and rebuilds the selected tab from the active tab, the three global filters and two click stores. That design keeps callbacks from trying to write into charts that are not currently mounted.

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

## 5. Data cleaning and provenance

The cleaning decisions are documented in [`data/README.md`](data/README.md). The derived columns are already present in the supplied local CSVs; the running app reads them and adds only `ChurnLabel` for readable chart labels.

- **Telco:** `TotalCharges` arrived as text with **11** blank strings. It was coerced to numeric and the blanks were filled with `0`, so no rows were lost. `SeniorCitizen` was mapped from `0/1` to `No/Yes`; tenure was bucketed into readable groups; add-on counts feed `CustomerValueSegment`; and a spend-per-tenure field was derived with a divide-by-zero guard.
- **Smartphones:** messy specification text was standardized into `_clean` columns, price was bucketed, `5G_or_not` was turned into a boolean flag, and a value-for-money score was derived from rating and spec information.
- **Telecom:** the raw `1/0` churn flag is relabelled `Yes/No` for display only. No statistic depends on that relabel.

The four startup validation lines guard the row and churn counts. They do not guarantee that a different download with the same filename will produce identical figures, so use the named source files described in `data/README.md`.

## 6. Walkthrough: churn analysis (Pages 1–2)

### Page 1 — Executive Overview

![Executive Overview](docs/screenshots/page01_executive-overview.png)

**What you see.** Five KPI cards summarize the current Telco selection: **7,043** customers, **1,869** churned, **26.54%** churn, **$64.76** average monthly charges and **32.4** months average tenure. A donut splits retained versus churned customers, and a horizontal bar ranks contract churn from low to high: **2.83%**, **11.27%** and **42.71%**.

**How to read it.** Click a donut slice or a contract bar to set a cross-filter shared with Page 2; use the clear button or switch tabs to reset it. The KPI cards change with the global filters, but the Welch and chi-square takeaways beneath the charts are fixed results from `calculations.py`.

**What it means.** Contract length is the cleanest opening signal in this dataset. A month-to-month customer churns at **42.71%**, while a two-year customer churns at **2.83%** — a gap large enough to anchor the whole project. You can see the interaction in the [contract-filter example](docs/screenshots/interaction-contract-filter.png) and the [donut cross-filter example](docs/screenshots/interaction-donut-crossfilter.png).

### Page 2 — Customer & Churn Analysis

![Customer and Churn Analysis](docs/screenshots/page02_customer-churn.png)

**What you see.** Seven views break the same filtered Telco slice down by tenure group, internet service, payment method, value segment, monthly charges, tenure and a tenure histogram. The charts show churn concentrated in the first 12 months (**47.4%**), among fiber customers (**41.9%**) and among electronic-check payers (**45.3%**).

**How to read it.** Read each bar as a rate within its group, not as a share of all customers. The stacked value-segment chart reacts to filters, while the written takeaway is fixed: high-value customers churn at **34.24%** versus **16.06%** in the low-value segment. Boxplots and the tenure histogram show that churners pay more on average (**$74.44** versus **$61.27**) and have shorter tenure (**17.98** versus **37.57** months).

**What it means.** Churn is front-loaded and associated with higher bills, fiber service and electronic-check payment. These are associations; they justify targeted pilots, not causal claims.

## 7. Walkthrough: usage and devices (Pages 3–4)

### Page 3 — Telecom Usage & Quality

![Telecom Usage and Service Quality](docs/screenshots/page03_telecom-usage.png)

**What you see.** This page uses the independent **100,000**-row usage dataset and its own Customer Value Segment dropdown. The default KPIs show **49.56%** churn, **57.91** average revenue, **484** average minutes, **5.96** dropped calls and **1.1** years average equipment age. Supporting views cover revenue, call quality, dropped and blocked calls, and value segments.

**How to read it.** The global Telco filters do not apply here. The segment bar reports the full-population rates **49.3%**, **50.3%** and **49.1%**; the [segment-filter example](docs/screenshots/interaction-segment-filter.png) shows the local control changing charts on this page only.

**What it means.** The dropped-call result is the most useful teaching moment. Churners average **5.82** dropped calls versus **6.09** for retained customers; Welch's test gives **t = −4.83** with **p ≈ 1.38e−06**. The difference is statistically detectable at this sample size but small, and the direction is opposite to the intuitive story. The app says this plainly rather than overstating it.

### Page 4 — Smartphone Analytics

![Smartphone Analytics](docs/screenshots/page04_smartphones.png)

**What you see.** The **980**-model catalogue has a local multi-brand filter. The default view reports an average price of **32,520.50** in source price units, a **56.02%** 5G share and a price–rating correlation of **0.2835**. Charts compare prices by brand, 5G price distributions and price against rating and specification fields.

**How to read it.** The fixed tests run on the full catalogue and do not change with the brand filter: the price-by-5G Welch result is **t = 9.77**, **p = 2.22e−21**, while **r = 0.2835** indicates only a weak price–rating relationship. The UI displays a currency-style symbol, but the source does not define a currency, so treat the numbers as source price units.

**What it means.** 5G models are priced differently in this catalogue, yet price is a poor proxy for rating. That is a useful warning against turning a weak correlation into a pricing rule.

## 8. Walkthrough: statistics, workings and model (Pages 5–7)

### Page 5 — Statistical Analysis

![Statistical Analysis](docs/screenshots/page05_statistics.png)

**What you see.** A hypothesis table lists each test with H0, H1, the statistic, the p-value, alpha `0.05`, the decision and an interpretation. The headline rows are MonthlyCharges by churn (**t = 18.41**, **8.59e−73**), tenure by churn (**t = −34.82**, **1.20e−232**), contract by churn (**χ² = 1184.60**, **5.86e−258**), dropped calls by churn (**t = −4.83**, **≈ 1.4e−06**), price versus rating (**r = 0.284**, **p < 0.001**) and price by 5G (**t = 9.77**, **2.22e−21**).

**How to read it.** Pair each test with the visual evidence below the table. The note at the bottom separates statistical significance from practical significance: with **100,000** usage rows, a very small dropped-call difference can produce a tiny p-value.

**What it means.** Contract, tenure and monthly charges carry strong, consistent signals in the Telco data. The dropped-call result reminds you to read the sign and the effect size, not just the p-value.

### Page 6 — Analytical Workings

![Analytical Workings](docs/screenshots/page06_calculations.png)

**What you see.** Five worked cards show numerator, denominator, formula, result and business interpretation: **1,869 / 7,043 → 26.54%**, **456,117 / 7,043 → $64.76**, **1,655 / 3,875 → 42.71%**, **549 / 980 → 56.02%** and **49,562 / 100,000 → 49.56%**. A descriptive table gives mean, median, min, max and standard deviation for the key variables.

**How to read it.** Follow one card from raw counts to the displayed percentage before moving on. The final worked example reconciles the fixed confusion matrix — TP **295**, FP **269**, FN **79**, TN **766** — to accuracy **75.30%**, precision **52.30%**, recall **78.88%** and F1 **0.629** on **1,409** test rows.

**What it means.** This page is the arithmetic audit trail. If a headline number on an earlier page surprises you, its derivation is here.

### Page 7 — Predictive Model

![Predictive Model](docs/screenshots/page07_predictive-model.png)

**What you see.** Six cards report the fixed model results: **75.3%** accuracy, **52.3%** precision, **78.8%** recall, **0.629** F1, **0.844** AUC and Logistic Regression. A heatmap shows the confusion matrix, and a signed coefficient chart puts tenure and monthly charges at the protective end and fiber service at the risk end.

**How to read it.** Recall matters when missing a churner costs more than sending an unnecessary retention offer. The coefficient directions are presented as directional evidence from an earlier model run, not as coefficients refitted here.

**What it means.** The model is useful for a discussion about trade-offs, but it is a benchmark artifact. This repository contains **no** training code and does **not** retrain at runtime.

## 9. Walkthrough: exploration and decision support (Pages 8–11)

### Page 8 — EDA

![Interactive EDA](docs/screenshots/page08_eda.png)

**What you see.** Four dropdowns choose a dataset, chart type, X column and Y column. Supported views include histogram, boxplot, scatter and a Pearson correlation heatmap. A missing-value summary sits beside the graph.

**How to read it.** Switching datasets resets X and Y to sensible defaults; large scatter plots are sampled for responsiveness. Every control and the graph live inside this page, so they cannot collide with the global filters.

**What it means.** EDA is the bridge between cleaning and formal testing: use it to inspect distributions, missingness and obvious groups before trusting a statistic.

### Page 9 — Insights and Traceability

![Insights and Traceability](docs/screenshots/page09_insights.png)

**What you see.** Seven cards repeat a consistent structure — finding, insight, business meaning, evidence and recommendation — followed by a traceability table naming the dataset, columns, visual, method and result behind each claim.

**How to read it.** The claims are fixed, not live filter outputs. Examples include contract churn **42.71%** versus **2.83%** with **χ² = 1184.60**, shorter tenure for churners (**17.98** versus **37.57** months), higher bills for churners (**$74.44** versus **$61.27**), a **56.02%** 5G share, price-by-5G **t = 9.77** and AUC **0.844**.

**What it means.** A stakeholder should be able to challenge any insight and find the evidence path immediately. That is the point of the traceability table.

### Page 10 — Recommendations

![Recommendations](docs/screenshots/page10_recommendations.png)

**What you see.** Seven priority-tagged cards pair each problem with evidence, a recommended action, expected business impact and the reason for the priority. High priority goes to month-to-month conversion and a first-year onboarding journey; medium priority covers bill review, a controlled network-quality pilot and risk scoring; low priority covers 5G financing and multi-factor device recommendations.

**How to read it.** Every action is framed as a pilot. The tests show association, not causation, and the priority labels rank evidence strength and directness rather than proven financial return.

**What it means.** Recommendations should be specific enough to test and modest enough to be honest.

### Page 11 — Project Defense

![Project Defense](docs/screenshots/page11_defense.png)

**What you see.** Interview-preparation material covering the business problem, data sources, cleaning, why the datasets were not joined, EDA, testing, the model, insights, limitations, future work and a Q&A section.

**How to read it.** Use it as a checklist for explaining design decisions under questioning. It covers why Welch's test is appropriate here, why RFM is absent without transaction history, and why joining unrelated ID spaces would fabricate relationships.

**What it means.** A portfolio project should be defensible beyond its charts: know what you did, what you did not do and why.

## 10. RAG in n8n: the companion system

![RAG architecture](rag-n8n/architecture.png)

The [`rag-n8n/`](rag-n8n/) folder documents a companion retrieval-augmented generation design: one workflow indexes private Google Drive documents into Qdrant through embeddings, and another answers Telegram questions through an agent backed by the vector store.

Read [`rag-n8n/README.md`](rag-n8n/README.md) for the Mermaid diagrams, node order and placeholder list. The two workflow references — [`add-data.workflow.json`](rag-n8n/add-data.workflow.json) and [`retrieve-data.workflow.json`](rag-n8n/retrieve-data.workflow.json) — are **sanitized reconstructions**, not original exports. No real credentials, tokens, chat IDs, folder IDs or service URLs are published, and the workflows have not been executed against a live n8n instance.

## 11. How to present this project

A clean demo follows the same order as the tabs:

1. Play the intro GIF or the linked MP4, then open Page 1 and explain the **42.71%** versus **2.83%** contract gap.
2. Click a contract bar and a donut slice to show scoped cross-filtering, then move to Page 2 for the tenure and payment breakdowns.
3. Switch to Page 3 and explicitly say that the global filters no longer apply. Use the dropped-call result to demonstrate honest interpretation.
4. Filter brands on Page 4, then use Pages 5 and 6 to connect each chart to a test statistic and a worked formula.
5. On Page 7, state the model metrics and immediately state that there is no retraining in the repository.
6. Close with Pages 9–11: traceability, pilots rather than causal claims, and the defense notes.

The three interaction screenshots linked earlier are useful if you are presenting offline: [contract filter](docs/screenshots/interaction-contract-filter.png), [donut cross-filter](docs/screenshots/interaction-donut-crossfilter.png) and [segment filter](docs/screenshots/interaction-segment-filter.png).

## 12. Limitations, tools and license

**Scope and honesty notes**

- Model metrics are fixed constants from an earlier run; the app does not train a model.
- The smartphone source does not define a currency; values are reported in source price units.
- The datasets are never joined because there is no valid shared key.
- There is no RFM analysis because no dataset contains transaction or recharge history.
- Recommendations are pilots based on association, not proven causal effects.
- The three CSVs are excluded from the repository; a fresh clone needs the files described in `data/README.md`.
- The n8n files are sanitized reference reconstructions, not original workflow exports.

**Tools:** Python, Plotly Dash, dash-bootstrap-components, Plotly, Pandas, NumPy and SciPy. The intro GIF and MP4 were produced locally with Pillow and ffmpeg; there is no narration.

**License:** [MIT](LICENSE) — Menna Rady. The third-party datasets are not included and remain subject to their own source terms.
