# =====================================================================
# pages/page8_eda.py — Interactive EDA
#
# The dataset/x/y/chart-type dropdowns and the eda-graph output all
# live INSIDE this page's own container. The callback that wires them
# together (registered in app.py) only ever fires from a dropdown that
# exists on this page, targeting a graph that exists on this same page
# — so it can never fire while another tab is showing and can never
# reference a component that has been removed from the DOM. This is
# the same safe pattern used for the Page 3 / Page 4 local filters.
# =====================================================================
from dash import dcc, html
import dash_bootstrap_components as dbc
import plotly.express as px

from theme import ORANGE, CARD_BORDER, FONT
from components import section_header
from data_loader import telco, telecom, phones

NUMERIC_COLS = {
    "Telco Churn": {
        "df": telco,
        "numeric": ["tenure", "MonthlyCharges", "TotalCharges_clean"],
        "category": ["Contract", "InternetService", "PaymentMethod", "Churn", "TenureGroup", "CustomerValueSegment"],
    },
    "Telecom Usage": {
        "df": telecom,
        "numeric": ["avgrev", "avgmou", "totcalls", "drop_vce_Mean", "blck_vce_Mean", "custcare_Mean", "DeviceAgeYears", "hnd_price"],
        "category": ["CustomerValueSegment", "ChurnLabel", "asl_flag"],
    },
    "Smartphones": {
        "df": phones,
        "numeric": ["price", "avg_rating", "ram_capacity", "internal_memory", "battery_capacity",
                    "primary_camera_rear", "screen_size", "num_cores"],
        "category": ["brand_name", "is_5G", "os_clean", "PriceSegment"],
    },
}
DATASET_OPTIONS = list(NUMERIC_COLS.keys())
CHART_TYPES = ["Histogram", "Boxplot", "Scatter", "Correlation Heatmap"]


def controls(dataset="Telco Churn", x="tenure", y="MonthlyCharges", chart_type="Histogram"):
    cfg = NUMERIC_COLS[dataset]
    all_cols = cfg["numeric"] + cfg["category"]
    return dbc.Row([
        dbc.Col([
            html.Label("Dataset", style={"fontSize": "11px", "fontWeight": "600"}),
            dcc.Dropdown(id="eda-dataset", options=DATASET_OPTIONS, value=dataset, clearable=False, style={"fontSize": "12px"}),
        ], width=3),
        dbc.Col([
            html.Label("Chart Type", style={"fontSize": "11px", "fontWeight": "600"}),
            dcc.Dropdown(id="eda-chart-type", options=CHART_TYPES, value=chart_type, clearable=False, style={"fontSize": "12px"}),
        ], width=3),
        dbc.Col([
            html.Label("X Variable", style={"fontSize": "11px", "fontWeight": "600"}),
            dcc.Dropdown(id="eda-x", options=all_cols, value=x if x in all_cols else all_cols[0], clearable=False, style={"fontSize": "12px"}),
        ], width=3),
        dbc.Col([
            html.Label("Y Variable (scatter only)", style={"fontSize": "11px", "fontWeight": "600"}),
            dcc.Dropdown(id="eda-y", options=cfg["numeric"], value=y if y in cfg["numeric"] else cfg["numeric"][0], clearable=False, style={"fontSize": "12px"}),
        ], width=3),
    ], style={"marginBottom": "14px"})


def missing_overview():
    rows = []
    for name, cfg in NUMERIC_COLS.items():
        df = cfg["df"]
        miss = df.isna().sum()
        miss = miss[miss > 0]
        rows.append(html.Li(f"{name}: {len(miss)} column(s) with missing values"
                             + (f" — worst: {miss.idxmax()} ({miss.max():,} missing, {miss.max()/len(df)*100:.1f}%)" if len(miss) else " — no missing values")))
    return html.Ul(rows, style={"fontSize": "12px"})


def make_graph(dataset, x, y, chart_type):
    cfg = NUMERIC_COLS.get(dataset, NUMERIC_COLS["Telco Churn"])
    df = cfg["df"]
    all_cols = cfg["numeric"] + cfg["category"]
    if x not in all_cols:
        x = all_cols[0]
    if y not in cfg["numeric"]:
        y = cfg["numeric"][0]

    if chart_type == "Correlation Heatmap":
        corr = df[cfg["numeric"]].corr()
        fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="Oranges", aspect="auto")
    elif chart_type == "Scatter" and x in cfg["numeric"]:
        sample = df.sample(min(5000, len(df)), random_state=1) if len(df) > 5000 else df
        fig = px.scatter(sample, x=x, y=y, opacity=0.5, color_discrete_sequence=[ORANGE])
    elif chart_type == "Boxplot":
        fig = px.box(df, x=x if x in cfg["category"] else None, y=y, color_discrete_sequence=[ORANGE])
    else:  # Histogram (default, or fallback if scatter picked with a categorical x)
        fig = px.histogram(df, x=x, color_discrete_sequence=[ORANGE], nbins=40 if x in cfg["numeric"] else None)

    fig.update_layout(margin=dict(t=20, b=30, l=10, r=10), height=420, font=dict(family=FONT))
    return fig


def graph_container(dataset="Telco Churn", x="tenure", y="MonthlyCharges", chart_type="Histogram"):
    fig = make_graph(dataset, x, y, chart_type)
    return dbc.Card(
        dcc.Graph(id="eda-graph", figure=fig, config={"displayModeBar": True}),
        style={"border": f"1px solid {CARD_BORDER}", "borderRadius": "8px", "padding": "10px", "marginBottom": "16px"},
        id="eda-graph-card",
    )


def layout():
    return html.Div([
        section_header("bi-sliders", "Choose Dataset & Variables"),
        html.Div(controls(), id="eda-controls"),
        html.Div(graph_container(), id="eda-graph-wrapper"),
        section_header("bi-clipboard-x", "Missing-Value Overview"),
        html.Div(missing_overview(), style={"backgroundColor": "#FFFFFF", "border": f"1px solid {CARD_BORDER}",
                                             "borderRadius": "8px", "padding": "14px 18px"}),
    ])
