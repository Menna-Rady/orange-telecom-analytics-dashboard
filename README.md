# Orange Smart Telecom & Device Analytics Dashboard

[![Watch the 8-minute walkthrough](media/preview.gif)](media/orange-dashboard-walkthrough.mp4)

An **11-page Plotly Dash analytics dashboard** plus a **sanitized RAG-in-n8n
reference system**. Built as an unofficial portfolio project on public datasets.
Not affiliated with Orange.

**Headline:** month-to-month customers churn at **42.71%**; two-year customers at
**2.83%**. That gap drives the whole dashboard.

**Runtime:** 8.65 minutes · [Download the full 1920×1080 walkthrough (MP4)](media/orange-dashboard-walkthrough.mp4) ·
[60-second teaser](media/orange-dashboard-teaser-60s.mp4) ·
[Captions (SRT)](media/captions.srt) ·
[Production notes](video/VERIFICATION.md)

## Contents

1. [What this project is](#1-what-this-project-is)
2. [Watch the walkthrough](#2-watch-the-walkthrough)
3. [Run it locally](#3-run-it-locally)
4. [The callback bug I fixed](#4-the-callback-bug-i-fixed)
5. [Architecture and data policy](#5-architecture-and-data-policy)
6. [Verified numbers](#6-verified-numbers)
7. [Honest limitations](#7-honest-limitations)
8. [The 11 pages](#8-the-11-pages)
9. [RAG in n8n](#9-rag-in-n8n)
10. [Tools used](#10-tools-used)
11. [Repository layout](#11-repository-layout)
12. [License](#12-license)

---

## 1. What this project is

This is a completion of an earlier `orange_dashboard_app__1_.py`, **not a
rebuild from scratch**. Pages 1 and 2 keep the original visual language — KPI
cards, filter rail, donut cross-filtering, colour system — and the remaining
nine pages were completed to match.

It answers three separate business questions:

- **Telco churn:** who leaves, and which contract/payment/tenure groups carry
  the risk? (7,043 customer rows)
- **Telecom usage and quality:** how do usage, revenue and call-quality metrics
  differ by churn and value segment? (100,000 usage rows)
- **Smartphones:** what does the 980-model catalogue say about price, rating,
  5G and value for money?

The three datasets are **never joined**. They describe different populations,
different grains and different ID spaces. The app says this on the pages where
it matters instead of inventing a key.

## 2. Watch the walkthrough

| Asset | Path | Notes |
| --- | --- | --- |
| Full video | [`media/orange-dashboard-walkthrough.mp4`](media/orange-dashboard-walkthrough.mp4) | 1920×1080, 30 fps, ~8.65 min, H.264, English narration and on-screen captions |
| Teaser | [`media/orange-dashboard-teaser-60s.mp4`](media/orange-dashboard-teaser-60s.mp4) | 60 s cut for a portfolio landing page |
| Preview | [`media/preview.gif`](media/preview.gif) | Looping preview, under 10 MB (WebP alternative also provided) |
| Captions | [`media/captions.srt`](media/captions.srt) | Generated from the timed narration script |
| Script | [`video/script.md`](video/script.md) | Every spoken claim has a source in code or data |

> The two MP4s are stored with **Git LFS**. Install [git-lfs](https://git-lfs.com/)
> before cloning if you want the actual video files. The GIF, WebP and SRT work
> without LFS.

The narration uses Microsoft `en-US-AndrewNeural` in a warm instructor style.
Audio was normalised to about **−16 LUFS**. There is no copyrighted music; the
only soundtrack is the generated voice.

## 3. Run it locally

> The data files are **not** in this repository. See [`data/README.md`](data/README.md)
> for provenance and how to obtain them.

```bash
git clone https://github.com/Menna-Rady/orange-telecom-analytics-dashboard.git
cd orange-telecom-analytics-dashboard
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Place the three CSVs in data/ as described in data/README.md
python app.py
```

Open **http://127.0.0.1:8050**. On startup the console prints four validation
lines; a healthy run looks like this:

```text
[validation] Telco rows: computed=7043 expected=7043 -> OK
[validation] Telco churned: computed=1869 expected=1869 -> OK
[validation] Telecom rows: computed=100000 expected=100000 -> OK
[validation] Smartphone rows: computed=980 expected=980 -> OK
```

`app.py` runs with `debug=False` for a clean demo.

## 4. The callback bug I fixed

The original app had two callbacks, `update_page1` and `update_page2`. Both
listened to the **sidebar filters**, which are always mounted, but wrote to
charts (`donut-chart`, `bar-chart`, `tenure-chart`, `payment-chart`,
`segment-chart`) that exist only while their own tab is visible.

Changing a filter on Page 3 therefore fired callbacks that tried to write into
components no longer in the DOM, producing Dash's *"A nonexistent object was
used in an Output"* error on every filter change on every non-1/2 tab.

**The fix:** one router callback, `render_page` in `app.py`, whose only `Output`
is the single always-present `page-content` container. It receives the active
tab, the three global filters and the cross-filter store, then builds the entire
subtree for the selected tab in one call. No callback can target a child that
might have been unmounted.

Pages 3, 4 and 8 keep small local callbacks for their own controls (value
segment, brand, EDA pickers). Every `Input` and `Output` there is created and
destroyed with that page, so those callbacks cannot fire while another tab is
showing. `app.config.suppress_callback_exceptions = True` is set only because
those dynamic components are not part of the very first layout; it is **not**
used to hide the old bug.

This was verified against a running server by switching tabs repeatedly,
changing global filters while on non-Telco tabs, using every local filter and
clicking chart cross-filters — all returned clean `200` responses with no server
exceptions.

## 5. Architecture and data policy

```text
app.py                 one router + local page callbacks
data_loader.py         loads 3 CSVs independently; no joins
calculations.py        audited metrics computed once at startup
components.py          KPI cards, traceability and recommendation cards
theme.py               #FF7900 on #1A1A1A, Segoe UI / Inter
pages/page1…page11     one module per tab
assets/styles.css      layout and typography
```

Global Contract / Internet Service / Payment Method filters apply **only** to
the Telco domain (Pages 1 and 2). Pages 3 and 4 have their own local filters.
Page 8's EDA pickers are local too.

Raw data is intentionally excluded from the repository because no verified
redistribution licence was found. The app is fully reproducible once you supply
your own lawfully obtained copies of the three named files.

## 6. Verified numbers

Every figure below was recalculated directly from the source CSVs and checked
against `calculations.py` and the startup validation log.

| Metric | Audited | Recomputed |
| --- | ---: | ---: |
| Telco rows / churned | 7,043 / 1,869 | 7,043 / 1,869 |
| Churn rate | 26.54% | 26.54% |
| Avg. monthly charges | $64.76 | $64.76 |
| Avg. tenure | 32.4 mo | 32.37 mo |
| Churn — Month-to-month | 42.71% | 42.71% |
| Churn — One year | 11.27% | 11.27% |
| Churn — Two year | 2.83% | 2.83% |
| High-value churn | — | 34.24% |
| Low-value churn | — | 16.06% |
| MonthlyCharges Welch t | — | 18.41, p≈8.6e−73 |
| Tenure Welch t | — | −34.82, p≈1.2e−232 |
| Contract × Churn χ² | 1184.60 | 1184.60, p≈5.9e−258 |
| Smartphone rows | 980 | 980 |
| Avg. price | ≈32,521 | 32,520.50 |
| 5G share | 56.0% | 56.02% |
| Price ↔ rating r | 0.284 | 0.2835 |
| Price by 5G t | 9.77 | 9.77, p≈2.2e−21 |
| Telecom rows | 100,000 | 100,000 |
| Usage-dataset churn | 49.56% | 49.56% |
| Dropped calls, churned vs retained | — | 5.82 vs 6.09, t=−4.83 |

One result was **corrected during the audit**: the dropped-calls difference is
statistically significant but small, and churners actually average *fewer*
dropped calls than retained customers. Pages 3, 5, 9 and 10 and the narration
now say this plainly instead of implying the opposite.

## 7. Honest limitations

- **Model metrics are declared constants.** Accuracy 75.3%, precision 52.3%,
  recall 78.8%, F1 0.629 and AUC 0.844 come from an earlier audited model run.
  The app does **not** retrain at runtime, so those figures cannot be reproduced
  from this repository alone. The confusion matrix (TP 295, FP 269, FN 79,
  TN 766; test n=1,409) was back-derived to reconcile with all four headline
  metrics; Page 6 shows the arithmetic.
- **No independent significance test is computed for the price↔rating
  correlation.** The app reports `r=0.2835` and `p<0.001`; an external check on
  n=879 gives `p≈1.04e−17`, but that check is not part of the app source.
- **Smartphone price units are not stated** in the source. Values look like INR;
  the app and video say "source units" rather than guessing a currency.
- **5G price averages are outlier-sensitive** (for example one ₹650,000 model
  with n=1), so the app avoids claiming every 5G phone costs more.
- **No RFM segmentation.** None of the three datasets has transaction or
  recharge history, so there is nothing to score. Fabricating it would be
  dishonest; Page 11 explains this.
- **Recommendations are pilots, not proven causes.** All statistical results
  here are associations, not causal effects.
- **The n8n JSON files are sanitized reference reconstructions**, not original
  workflow exports; no export existed in the supplied project tree.

A line-by-line record of the audit edits is in [`docs/CHANGES.md`](docs/CHANGES.md).

## 8. The 11 pages

| # | Page | Thumbnail |
| ---: | --- | --- |
| 1 | Executive Overview | [![Executive Overview](docs/screenshots/thumb_page01_executive-overview.jpg)](docs/screenshots/page01_executive-overview.png) |
| 2 | Customer & Churn | [![Customer & Churn](docs/screenshots/thumb_page02_customer-churn.jpg)](docs/screenshots/page02_customer-churn.png) |
| 3 | Telecom Usage & Quality | [![Telecom Usage](docs/screenshots/thumb_page03_telecom-usage.jpg)](docs/screenshots/page03_telecom-usage.png) |
| 4 | Smartphone Analytics | [![Smartphones](docs/screenshots/thumb_page04_smartphones.jpg)](docs/screenshots/page04_smartphones.png) |
| 5 | Statistical Analysis | [![Statistics](docs/screenshots/thumb_page05_statistics.jpg)](docs/screenshots/page05_statistics.png) |
| 6 | Calculations | [![Calculations](docs/screenshots/thumb_page06_calculations.jpg)](docs/screenshots/page06_calculations.png) |
| 7 | Predictive Model | [![Model](docs/screenshots/thumb_page07_predictive-model.jpg)](docs/screenshots/page07_predictive-model.png) |
| 8 | Interactive EDA | [![EDA](docs/screenshots/thumb_page08_eda.jpg)](docs/screenshots/page08_eda.png) |
| 9 | Insights + traceability | [![Insights](docs/screenshots/thumb_page09_insights.jpg)](docs/screenshots/page09_insights.png) |
| 10 | Recommendations | [![Recommendations](docs/screenshots/thumb_page10_recommendations.jpg)](docs/screenshots/page10_recommendations.png) |
| 11 | Project Defense | [![Defense](docs/screenshots/thumb_page11_defense.jpg)](docs/screenshots/page11_defense.png) |

Real interaction evidence:
[contract filter](docs/screenshots/interaction-contract-filter.png) ·
[donut cross-filter](docs/screenshots/interaction-donut-crossfilter.png) ·
[segment filter](docs/screenshots/interaction-segment-filter.png).

## 9. RAG in n8n

[![RAG architecture](rag-n8n/architecture.png)](rag-n8n/README.md)

Two workflows: **Add Data** indexes private Google Drive documents into Qdrant
via the Default Data Loader and OpenAI Embeddings; **Retrieve Data** starts from
a Telegram message, uses an AI Agent with Google Gemini / OpenRouter, Simple
Memory and a vector-store tool, then sends a grounded answer back to Telegram.

See [`rag-n8n/README.md`](rag-n8n/README.md) for the Mermaid diagrams, node
order, placeholder list and limits. **No real credentials, tokens, chat IDs,
folder IDs or Qdrant URLs are published.**

## 10. Tools used

**Dashboard:** Python, Plotly Dash, dash-bootstrap-components, Pandas, NumPy,
SciPy.

**Video:** Remotion 4.0.547, React, TypeScript, edge-tts, Playwright, ffmpeg,
Pillow.

**RAG reference:** n8n, Telegram, Google Drive, Qdrant, OpenAI Embeddings,
Google Gemini, OpenRouter.

## 11. Repository layout

```text
app.py, calculations.py, components.py, data_loader.py, theme.py
pages/                  11 Dash page modules
assets/styles.css
data/README.md          data provenance (raw files excluded)
docs/screenshots/       real 2× screenshots and thumbnails
rag-n8n/                sanitized workflow JSON, diagrams, README
media/                  final MP4/teaser/GIF/WebP/captions
video/                  script, capture/audio builders, Remotion source, verification
.env.example            placeholders only
LICENSE                 MIT
```

## 12. License

[MIT](LICENSE) — Menna Rady. Dashboard code, script, diagrams and video
production assets are covered. The third-party datasets are **not** included
and remain subject to their own source terms.
