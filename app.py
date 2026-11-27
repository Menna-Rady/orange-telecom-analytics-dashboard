# =====================================================================
# Orange Smart Telecom & Device Analytics — Interactive Dashboard
# app.py — main entry point
# =====================================================================
#
# WHAT WAS BROKEN AND HOW IT WAS FIXED
# -------------------------------------------------------------------
# The previous version had TWO separate callbacks:
#   update_page1() -> Output(donut-chart), Output(bar-chart), Output(kpi-row), ...
#   update_page2() -> Output(tenure-chart), Output(payment-chart), ...
# Both were triggered by the SIDEBAR FILTERS (contract/internet/payment
# checklists), which are ALWAYS present in the layout on every tab.
# But donut-chart / bar-chart / tenure-chart / etc. only exist in the
# DOM while their own tab is showing. So: change a filter while on
# Page 3 -> update_page1 and update_page2 both fire (their Inputs
# changed) -> Dash tries to push new `figure`/`children` to components
# that no longer exist -> "A nonexistent object was used in an Output"
# errors accumulate on every filter change on every non-1/2 tab.
#
# THE FIX
# -------------------------------------------------------------------
# There is now exactly ONE callback (`render_page`) whose Output is
# the single, ALWAYS-PRESENT `page-content` container. It takes the
# active tab + the global filters + the cross-filter store as Inputs,
# and internally builds and returns the *entire* subtree for whichever
# tab is currently selected. Nothing ever targets a child component
# that might already be gone — there's only ever one Output, and it
# always exists.
#
# Pages 3, 4 and 8 additionally have small, page-LOCAL controls
# (segment filter, brand filter, EDA variable pickers). Those get
# their own tiny callbacks, but critically: every Input and every
# Output in those callbacks lives INSIDE the same page and is
# created/destroyed together with it. A component that doesn't exist
# can't emit a click/change event, so those callbacks physically
# cannot fire while a different tab is showing — no suppression
# tricks needed, just correct component lifetime scoping.
#
# `suppress_callback_exceptions = True` is set below because pages
# 3/4/8's local components are not part of the *initial* page load
# (only Page 1 is). This is standard, required Dash configuration for
# any multi-page app that swaps `children` dynamically — it only
# disables Dash's build-time layout validation, it does not hide or
# swallow the runtime bug above (that bug is fixed architecturally,
# not suppressed).
# =====================================================================

from dash import Dash, dcc, html, Input, Output, State, ctx
import dash_bootstrap_components as dbc

from theme import ORANGE, DARK, GREY, PANEL_BG, CARD_BG, CARD_BORDER, SELECT_BLUE, FONT, BOOTSTRAP_ICONS
from components import kpi_card
from data_loader import CONTRACT_OPTIONS, INTERNET_OPTIONS, PAYMENT_OPTIONS
from calculations import apply_telco_filters, compute_page_metrics, VALIDATION_LOG

from pages import (
    page1_overview, page2_churn, page3_usage, page4_smartphones,
    page5_statistics, page6_calculations, page7_predictive,
    page8_eda, page9_insights, page10_recommendations, page11_defense,
)

# ---------------------------------------------------------------------
# Startup validation log (console only) — confirms the audited numbers
# still reconcile against the source CSVs every time the app boots.
# ---------------------------------------------------------------------
for name, actual, expected, ok in VALIDATION_LOG:
    status = "OK" if ok else "MISMATCH"
    print(f"[validation] {name}: computed={actual} expected={expected} -> {status}")

PAGE_TABS = [
    ("tab-1", "1. Executive Overview"),
    ("tab-2", "2. Customer & Churn"),
    ("tab-3", "3. Telecom Usage & Quality"),
    ("tab-4", "4. Smartphone Analytics"),
    ("tab-5", "5. Statistical Analysis"),
    ("tab-6", "6. Calculations"),
    ("tab-7", "7. Predictive Model"),
    ("tab-8", "8. EDA"),
    ("tab-9", "9. Insights"),
    ("tab-10", "10. Recommendations"),
    ("tab-11", "11. Project Defense"),
]
TELCO_FILTER_TABS = {"tab-1", "tab-2"}  # sidebar filters only apply to these

# ---------------------------------------------------------------------
# App init
# ---------------------------------------------------------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP, BOOTSTRAP_ICONS])
app.title = "Orange Smart Telecom & Device Analytics"
server = app.server
app.config.suppress_callback_exceptions = True  # see note at top of file


def filter_section(title, icon_class, checklist_id, options):
    return html.Div(
        style={"marginBottom": "20px"},
        children=[
            html.Div(
                [html.I(className=f"bi {icon_class}", style={"marginRight": "6px", "color": ORANGE}),
                 html.Span(title, style={"fontWeight": "600", "fontSize": "12px"})],
                style={"marginBottom": "8px"},
            ),
            dcc.Checklist(
                id=checklist_id,
                options=[{"label": html.Span(o, style={"marginLeft": "6px"}), "value": o} for o in options],
                value=list(options),
                labelStyle={
                    "display": "flex", "alignItems": "center",
                    "backgroundColor": "#FFFFFF", "border": f"1px solid {CARD_BORDER}",
                    "borderRadius": "16px", "padding": "5px 12px", "marginBottom": "6px",
                    "fontSize": "12px", "cursor": "pointer",
                },
                inputStyle={"accentColor": ORANGE, "cursor": "pointer"},
            ),
        ],
    )


# ---------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------
app.layout = dbc.Container(
    fluid=True,
    style={"backgroundColor": PANEL_BG, "fontFamily": FONT, "padding": "0", "minHeight": "100vh"},
    children=[
        dcc.Store(id="click-dim", data=None),
        dcc.Store(id="click-val", data=None),

        html.Div(
            style={"backgroundColor": DARK, "padding": "14px 24px", "display": "flex",
                   "alignItems": "center", "justifyContent": "space-between"},
            children=[
                html.Div(
                    style={"display": "flex", "alignItems": "center", "gap": "14px"},
                    children=[
                        html.Div("orange", style={"backgroundColor": ORANGE, "color": "white",
                                                   "fontWeight": "700", "padding": "8px 14px",
                                                   "borderRadius": "6px", "fontSize": "14px"}),
                        html.Div([
                            html.Div([html.Span("Orange ", style={"color": ORANGE}),
                                      html.Span("Smart Telecom & Device Analytics", style={"color": "white"})],
                                     style={"fontWeight": "700", "fontSize": "16px"}),
                            html.Div("Interactive Dashboard — 11-page Analytics Application", style={"color": ORANGE, "fontSize": "11px"}),
                        ]),
                    ],
                ),
                html.Div("Data as of: Latest Available", style={"color": "#CCCCCC", "fontSize": "11px"}),
            ],
        ),

        html.Div(
            "Business context only — analysis based on public datasets, not real Orange customer data.",
            style={"backgroundColor": "#FFF3E6", "color": ORANGE, "fontSize": "11px",
                   "padding": "6px 24px", "borderBottom": f"1px solid {CARD_BORDER}"},
        ),

        dcc.Tabs(
            id="page-tabs", value="tab-1",
            style={"backgroundColor": CARD_BG},
            children=[
                dcc.Tab(label=label, value=val, style={"fontSize": "11px", "padding": "8px"},
                        selected_style={"fontSize": "11px", "padding": "8px", "fontWeight": "700",
                                        "borderTop": f"3px solid {ORANGE}", "color": ORANGE})
                for val, label in PAGE_TABS
            ],
        ),

        dbc.Row(
            style={"margin": "0"},
            children=[
                dbc.Col(
                    width=2,
                    style={"backgroundColor": PANEL_BG, "padding": "16px 12px"},
                    children=[
                        html.Div([
                            html.I(className="bi bi-funnel-fill", style={"marginRight": "6px", "color": ORANGE}),
                            html.Span("Filters", style={"fontWeight": "700", "fontSize": "13px"}),
                        ], style={"marginBottom": "6px"}),
                        html.Div(id="filter-scope-note", style={"fontSize": "10px", "color": GREY, "marginBottom": "12px"}),

                        filter_section("Contract", "bi-file-earmark-text", "contract-filter", CONTRACT_OPTIONS),
                        filter_section("Internet Service", "bi-wifi", "internet-filter", INTERNET_OPTIONS),
                        filter_section("Payment Method", "bi-credit-card", "payment-filter", PAYMENT_OPTIONS),

                        html.Hr(),
                        html.Div(id="selection-badge", style={"fontSize": "11px"}),
                        dbc.Button(
                            [html.I(className="bi bi-x-circle", style={"marginRight": "6px"}), "Clear chart selection"],
                            id="clear-selection-btn", size="sm", color="light",
                            style={"fontSize": "11px", "marginTop": "6px", "width": "100%",
                                   "border": f"1px solid {CARD_BORDER}"},
                        ),
                    ],
                ),
                dbc.Col(width=10, style={"padding": "16px 24px"}, id="page-content"),
            ],
        ),
    ],
)


# ---------------------------------------------------------------------
# ONE router callback — builds the entire active page every time.
# Output is always `page-content`, which always exists. See file
# header for the full explanation of why this fixes the bug.
# ---------------------------------------------------------------------
@app.callback(
    Output("page-content", "children"),
    Input("page-tabs", "value"),
    Input("contract-filter", "value"),
    Input("internet-filter", "value"),
    Input("payment-filter", "value"),
    Input("click-dim", "data"),
    Input("click-val", "data"),
)
def render_page(tab, contracts, internet_services, payments, click_dim, click_val):
    filtered = apply_telco_filters(contracts, internet_services, payments, click_dim, click_val)
    m = compute_page_metrics(filtered)

    if tab == "tab-1":
        return page1_overview.layout(m, click_dim, click_val)
    if tab == "tab-2":
        return page2_churn.layout(filtered, m, click_dim, click_val)
    if tab == "tab-3":
        return page3_usage.layout()
    if tab == "tab-4":
        return page4_smartphones.layout()
    if tab == "tab-5":
        return page5_statistics.layout()
    if tab == "tab-6":
        return page6_calculations.layout()
    if tab == "tab-7":
        return page7_predictive.layout()
    if tab == "tab-8":
        return page8_eda.layout()
    if tab == "tab-9":
        return page9_insights.layout()
    if tab == "tab-10":
        return page10_recommendations.layout()
    if tab == "tab-11":
        return page11_defense.layout()
    return html.Div("Unknown page.")


@app.callback(Output("filter-scope-note", "children"), Input("page-tabs", "value"))
def filter_scope_note(tab):
    if tab in TELCO_FILTER_TABS:
        return "Applies to this Telco Churn page."
    return "These filters apply to Pages 1–2 (Telco Churn) only — Pages 3/4 have their own local filters (independent datasets, no shared key)."


# ---------------------------------------------------------------------
# Chart-click cross-filter capture. Safe: donut-chart / bar-chart only
# exist on tab-1, so this callback can only ever fire while tab-1 is
# active or via the always-present clear button / tab switch.
# ---------------------------------------------------------------------
@app.callback(
    Output("click-dim", "data"),
    Output("click-val", "data"),
    Input("donut-chart", "clickData"),
    Input("bar-chart", "clickData"),
    Input("clear-selection-btn", "n_clicks"),
    Input("page-tabs", "value"),
    State("click-dim", "data"),
    State("click-val", "data"),
    prevent_initial_call=True,
)
def capture_click(donut_click, bar_click, clear_clicks, tab, cur_dim, cur_val):
    trigger = ctx.triggered_id

    if trigger in ("clear-selection-btn", "page-tabs"):
        return None, None

    if trigger == "donut-chart" and donut_click:
        val = donut_click["points"][0]["label"]
        if cur_dim == "churn" and cur_val == val:
            return None, None
        return "churn", val

    if trigger == "bar-chart" and bar_click:
        val = bar_click["points"][0]["y"]
        if cur_dim == "contract" and cur_val == val:
            return None, None
        return "contract", val

    return cur_dim, cur_val


@app.callback(
    Output("selection-badge", "children"),
    Input("click-dim", "data"),
    Input("click-val", "data"),
)
def show_badge(click_dim, click_val):
    if not click_dim:
        return html.Div([
            html.I(className="bi bi-info-circle", style={"marginRight": "4px", "color": GREY}),
            "No chart selection active",
        ], style={"color": GREY})
    label = "Churn" if click_dim == "churn" else "Contract"
    return html.Div([
        html.I(className="bi bi-funnel-fill", style={"marginRight": "4px", "color": SELECT_BLUE}),
        f"Filtered by {label} = ",
        html.B(click_val),
    ], style={"color": SELECT_BLUE})


# ---------------------------------------------------------------------
# Page 3 local filter (Customer Value Segment). Input + Output both
# live only inside the Page 3 subtree -> cannot fire from other tabs.
# ---------------------------------------------------------------------
@app.callback(
    Output("telecom-charts-container", "children"),
    Input("telecom-segment-filter", "value"),
    prevent_initial_call=True,
)
def update_page3(segment):
    return page3_usage.charts(segment)


# ---------------------------------------------------------------------
# Page 4 local filter (Brand). Same safe, page-scoped pattern.
# ---------------------------------------------------------------------
@app.callback(
    Output("phone-charts-container", "children"),
    Input("phone-brand-filter", "value"),
    prevent_initial_call=True,
)
def update_page4(brands):
    return page4_smartphones.charts(brands)


# ---------------------------------------------------------------------
# Page 8 EDA — dataset change refreshes the X/Y variable choices;
# any control change refreshes the graph. All Inputs/Outputs are
# page-8-local.
# ---------------------------------------------------------------------
@app.callback(
    Output("eda-x", "options"),
    Output("eda-x", "value"),
    Output("eda-y", "options"),
    Output("eda-y", "value"),
    Input("eda-dataset", "value"),
    prevent_initial_call=True,
)
def update_eda_options(dataset):
    cfg = page8_eda.NUMERIC_COLS[dataset]
    all_cols = cfg["numeric"] + cfg["category"]
    return all_cols, all_cols[0], cfg["numeric"], cfg["numeric"][0]


@app.callback(
    Output("eda-graph-wrapper", "children"),
    Input("eda-dataset", "value"),
    Input("eda-chart-type", "value"),
    Input("eda-x", "value"),
    Input("eda-y", "value"),
    prevent_initial_call=True,
)
def update_eda_graph(dataset, chart_type, x, y):
    return page8_eda.graph_container(dataset, x, y, chart_type)


# ---------------------------------------------------------------------
# RUN
# ---------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=False)
