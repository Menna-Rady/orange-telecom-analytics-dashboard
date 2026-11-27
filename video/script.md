# Orange dashboard walkthrough — narration script

Language: English. Voice: `en-US-AndrewNeural` (Microsoft Learn / Virtual Training Day instructor tone).
Every number in this script is checked against `calculations.py`, the CSVs, or the page source. See `video/VERIFICATION.md`.

> Read-through note: this script was synthesised once, reviewed for stiff phrasing, and scene durations were re-timed against the measured TTS audio before the final render.

## Scene 01 — cold open (headline)

Month-to-month customers churn at forty-two point seven one percent. Two-year customers? Two point eight three. That gap is the headline of this project.

## Scene 02 — title card

Orange Smart Telecom and Device Analytics. An unofficial portfolio project, built on public datasets. Not affiliated with Orange.

## Scene 03 — context

We start with three separate public datasets, and we deliberately never join them. Telco churn has seven thousand forty-three customer rows. Telecom usage has one hundred thousand. The smartphone catalogue has nine hundred eighty. They describe different populations, different grains, and different ID spaces, so there is no honest key to join them. We keep them separate, and we say so on every page that matters. That discipline costs us a single unified customer view, but it buys honesty: no invented relationships, no misleading joins.

## Scene 04 — page 1, Executive Overview

This is the Executive Overview. Seven thousand forty-three Telco customers, one thousand eight hundred sixty-nine churned, a churn rate of twenty-six point five four percent. Average monthly charge is about sixty-four dollars and seventy-six cents, and average tenure is about thirty-two months. Notice the sidebar filters. They change the counts and rates on this page only. I'll click month-to-month off, and the KPIs update. Now, if I click a slice in the churn donut, the bar chart cross-filters with it. This part trips people up: the filters are scoped to the Telco pages, so they never silently filter the other datasets.

## Scene 05 — page 2, Customer & Churn

Page two asks where churn concentrates. Tenure groups show risk front-loaded: the median churner has ten months, versus thirty-eight for someone who stays. Fiber-optic customers churn more than DSL, and electronic-check payers churn far more than customers on automatic payment. The value-segment chart is a good lesson in checking the data: high-value customers churn at thirty-four point two four percent, while low-value customers churn at sixteen point zero six. That's the opposite of what I first expected, so the page says it plainly.

## Scene 06 — page 3, Telecom Usage & Quality

Page three uses the separate one-hundred-thousand-row usage dataset. Overall churn is forty-nine point five six percent. We can filter by customer value segment and look at dropped calls, blocked calls, revenue, minutes, and device age. Here's a result I want you to take away carefully. The dropped-calls t-test is significant, t equals minus four point eight three, but churned customers average five point eight two dropped calls and retained customers average six point zero nine. The difference is real at this sample size, small in absolute terms, and opposite to the intuitive story. We should not sell it as a primary churn driver.

## Scene 07 — page 4, Smartphone Analytics

The smartphone catalogue has nine hundred eighty models. Fifty-six point zero two percent are five-G. Prices average about thirty-two thousand five hundred, in unspecified source units, and the correlation between price and rating is only zero point two eight four. Five-G phones cost substantially more: about forty-three thousand two hundred versus eighteen thousand nine hundred, t equals nine point seven seven. There's a brand filter, and notice that the headline statistics stay fixed while the chart changes. One honest caveat: a few very expensive models pull that average, so I avoid saying every five-G phone is pricier.

## Scene 08 — page 5, Statistical Analysis

Page five is the statistical backbone. Welch t-tests compare monthly charges and tenure by churn. Monthly charges give t equals eighteen point four one, p about eight point six times ten to the minus seventy-three. Tenure gives t equals minus thirty-four point eight two, p about one point two times ten to the minus two hundred thirty-two. The chi-square test for contract by churn is eleven hundred eighty-four point six, p about five point nine times ten to the minus two hundred fifty-eight. We use Welch because the group variances and sizes differ. A tiny p-value tells us the pattern is unlikely under the null. It does not tell us the effect is large, or that one thing causes another.

## Scene 09 — page 6, Calculations

Page six shows the workings. It reconciles the churn counts, the contract percentages, and the test statistics from the same calculations module the dashboard imports. It also shows the confusion-matrix arithmetic for the model, and the dropped-calls note we just discussed. If you change a filter upstream, these audited tests stay fixed on purpose, and the page labels them as fixed. That separation between live descriptive counts and fixed inferential results is a design decision I'd keep in any rebuild. It also makes the audit trail obvious to anyone reading the code.

## Scene 10 — page 7, Predictive Model

Page seven is the predictive model, a logistic regression with accuracy seventy-five point three percent, precision fifty-two point three percent, and recall seventy-eight point eight percent. F-one is zero point six two nine, and A-U-C is zero point eight four four. The confusion matrix shows two hundred ninety-five true positives and seventy-nine false negatives on a fourteen-hundred-nine-row test set. For churn, recall matters: missing a customer who is about to leave usually costs more than an extra retention call. The top positive driver is fiber-optic service; the strongest negative driver is tenure. The metrics are declared audited constants in this build, so I won't claim the model retrains at runtime.

## Scene 11 — page 8, Interactive EDA

Page eight is the interactive EDA. You pick a dataset, a chart type, and the X and Y columns, and the page redraws live. It's the part I'd hand to a stakeholder who wants to ask their own question without editing code. The controls are local to this page, so they come and go with it and cannot break callbacks on the other tabs. That sounds small, but it's the architectural fix that makes the whole eleven-page app stable. In a live demo, that means a stakeholder can explore without me worrying that one tab will break another. It is a small architectural detail, but it is why the demo stays calm.

## Scene 12 — page 9, Insights

Page nine collects seven validated insights, each with a traceability row: the dataset, columns, chart, measure, method, result, business meaning, and recommendation. That table is my favorite engineering choice, because it stops an insight from floating free of its evidence. One row now reads honestly that the dropped-call gap is small and opposite to intuition. Another says high-value churn is higher than low-value churn. If a number cannot be traced back to a column and a test, I cut it from the script.

## Scene 13 — page 10, Recommendations

Page ten turns evidence into actions, with problem, evidence, action, expected impact, priority, and reason for each. It opens with a caveat: these are associations, not proven causes, so treat each action as a pilot and measure it. The high-priority items are contract upgrades and early-life onboarding. Medium items cover bill reviews, a measured network-quality test, and a churn-score pilot. Low-priority items are device bundling and multi-factor recommendations. I'm careful not to call any of them a guaranteed win.

## Scene 14 — page 11, Project Defense

Page eleven is the defense page: the interview Q and A I'd use to explain design choices. Why no joins, why Welch instead of Student's t-test, why logistic regression, what A-U-C means, why R-F-M was not built. The honest answer on R-F-M is simple: none of these datasets has transaction history, so there is nothing to score. The limitation slide says public benchmark data, not real Orange customers, and a linear model with all the constraints that brings. Those are the answers I would want if I were sitting on the other side of the table.

## Scene 15 — RAG in n8n

Separately, I built a RAG system in n-eight-n. Think of it as two workflows. On the left, Add Data starts manually, searches Google Drive, downloads the file, and inserts chunks into Qdrant with an OpenAI embedding model. On the right, Retrieve Data starts when a Telegram message arrives. An agent uses Google Gemini and an Open-Router chat model, keeps conversation context in simple memory, and calls a vector-store tool to answer from my private documents. The nodes appear in execution order, the connectors draw themselves, and the dots show the request path. A typical question is: what did I say about onboarding in the first twelve months? The bot answers from the retrieved passages, not from memory. Notice that indexing is a separate step. If a document changes, you re-run Add Data; the bot does not read Google Drive live on every question. That keeps the chat fast and the source set explicit. Credentials in the exported JSON are placeholders; no real tokens, folder IDs, or Qdrant URLs are published. That separation makes the source set predictable.

## Scene 16 — close

Eleven Dash pages, three datasets kept separate, and one question I kept coming back to: can we show the evidence, not just the result? Next I'd add reproducible model training and time-based validation. The code is on GitHub at github dot com slash Menna-Rady slash orange-telecom-analytics-dashboard. I'm Menna Rady. Unofficial portfolio project, not affiliated with Orange.
