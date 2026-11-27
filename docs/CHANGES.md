# Changes made during the audit

## App behaviour

**No architectural changes.** The Dash app still has one router callback plus
page-local callbacks, and the module layout is unchanged. `python app.py` boots
with all four `[validation]` lines reporting `OK`, and the server returns HTTP
200 at `http://127.0.0.1:8050`.

The only source edits were corrections to misleading narrative text where the
wording contradicted the audited data:

| File | Correction |
| --- | --- |
| `pages/page3_usage.py` | Dropped-call note now states churned mean **5.82** vs retained **6.09**: a real but small difference in the *opposite* direction to the intuitive story. |
| `pages/page5_statistics.py` | Interpretation of the dropped-calls t-test now says retained customers average slightly more dropped calls. |
| `pages/page2_churn.py` | Value-segment takeaway now states high-value churn **34.24%** vs low-value **16.06%**, matching the computed values. |
| `pages/page9_insights.py` | `INS-04` finding, insight, meaning, evidence and recommendation were corrected; `TRACE_ROWS` updated. `INS-01` superlative softened. `INS-03` gained a tenure-adjusted caveat. |
| `pages/page10_recommendations.py` | Removed unsupported effect-size superlatives. Dropped-call recommendation now cites retained **6.09** vs churners **5.82** and frames the action as a pilot with a control group. |

These are accuracy fixes only — no charts, callbacks, data loaders or computed
metrics were changed.

## Security and publishing

- A full-tree regex scan was run for Telegram bot tokens, OpenAI/OpenRouter
  keys, Google API keys, GitHub tokens, bearer tokens, OAuth secrets, Qdrant
  URLs/keys, Google Drive folder IDs and generic API-key patterns.
- **No real credential was found in the supplied project tree.** There was
  nothing to redact from existing files.
- No original n8n workflow export existed anywhere on the local `C:` or `D:`
  drives. `rag-n8n/*.workflow.json` are clearly labelled sanitized
  reconstructions from the project description, with every credential, token,
  chat ID, folder ID, collection name and URL replaced by a `YOUR_…` placeholder.
- `.env.example` contains placeholders only. `.env` is gitignored.

## Data licensing

- `data/Fact_TelcoChurn.csv`, `data/Fact_TelecomCustomer.csv`,
  `data/Dim_Smartphones.csv` and `cleaned_data.xlsx` are **not committed**.
- The workbook's `Cleaning_Notes` says the Telco data came from Kaggle, but no
  licence or canonical URL is recorded for any of the three datasets. Since
  redistribution rights could not be verified, `data/README.md` explains how to
  obtain lawfully sourced copies instead.
- No file in the published tree exceeds 50 MB before the final media render;
  the main MP4 is checked against the 90/100 MB limits in
  `video/VERIFICATION.md`.
