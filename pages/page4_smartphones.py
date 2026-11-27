# =====================================================================
# pages/page4_smartphones.py — Smartphone Analytics
# Independent dataset (980 rows). Own local filter (Brand).
# =====================================================================
from dash import dcc, html
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px

from theme import ORANGE, CHURN_RED, RETAIN_GREEN, SELECT_BLUE, FONT
from components import kpi_card, chart_card, info_box
from data_loader import phones, BRAND_OPTIONS
from calculations import PHONES


def _filtered(brands):
    if not brands:
        return phones
    return phones[phones["brand_name"].isin(brands)]


def controls(brands):
    return html.Div([
        html.Span("Brand: ", style={"fontSize": "12px", "fontWeight": "600", "marginRight": "8px"}),
        dcc.Dropdown(
            id="phone-brand-filter", options=[{"label": b.title(), "value": b} for b in BRAND_OPTIONS],
            value=brands or [], multi=True, placeholder="All brands",
            style={"width": "480px", "display": "inline-block", "fontSize": "12px"},
        ),
    ], style={"display": "flex", "alignItems": "center", "marginBottom": "14px"})


def charts(brands):
    df = _filtered(brands)
    total = len(df)

    kpis = dbc.Row([
        dbc.Col(kpi_card("bi-phone-fill", "Smartphones (selection)", f"{total:,}"), width=2),
        dbc.Col(kpi_card("bi-tag-fill", "Average Price", f"₹{df['price'].mean():,.0f}" if total else "—"), width=2),
        dbc.Col(kpi_card("bi-broadcast", "5G Share", f"{(df['5G_or_not']==1).mean()*100:.1f}%" if total else "—"), width=2),
        dbc.Col(kpi_card("bi-star-fill", "Average Rating", f"{df['avg_rating'].mean():.2f}/10" if total else "—"), width=2),
        dbc.Col(kpi_card("bi-battery-full", "Average Battery", f"{df['battery_capacity'].mean():,.0f} mAh" if total else "—"), width=2),
        dbc.Col(kpi_card("bi-graph-up", "Price ↔ Rating corr.", f"r = {PHONES['price_rating_corr']:.3f}"), width=2),
    ], style={"marginBottom": "16px"})

    price_brand = df.groupby("brand_name")["price"].mean().sort_values(ascending=False).head(15)
    brand_fig = go.Figure(data=[go.Bar(x=price_brand.values, y=[b.title() for b in price_brand.index], orientation="h", marker_color=ORANGE)])
    brand_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=340, xaxis_title="Average Price", font=dict(family=FONT),
                             yaxis=dict(autorange="reversed"))

    price_5g_fig = px.box(df, x="is_5G", y="price", color="is_5G",
                           color_discrete_map={"5G": SELECT_BLUE, "No 5G": "#B0B0B0"})
    price_5g_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=300, showlegend=False, font=dict(family=FONT))

    price_dist_fig = px.histogram(df, x="price", nbins=40, color_discrete_sequence=[ORANGE])
    price_dist_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=300, font=dict(family=FONT))

    rating_price_fig = px.scatter(df, x="price", y="avg_rating", color="is_5G", opacity=0.6,
                                   color_discrete_map={"5G": SELECT_BLUE, "No 5G": "#B0B0B0"})
    rating_price_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=300, font=dict(family=FONT),
                                    legend=dict(orientation="h", y=-0.2))

    ram_price_fig = px.scatter(df, x="ram_capacity", y="price", color="is_5G", opacity=0.6,
                                color_discrete_map={"5G": SELECT_BLUE, "No 5G": "#B0B0B0"})
    ram_price_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=300, font=dict(family=FONT),
                                 legend=dict(orientation="h", y=-0.2), xaxis_title="RAM (GB)")

    storage_price_fig = px.scatter(df, x="internal_memory", y="price", color="is_5G", opacity=0.6,
                                    color_discrete_map={"5G": SELECT_BLUE, "No 5G": "#B0B0B0"})
    storage_price_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=300, font=dict(family=FONT),
                                     legend=dict(orientation="h", y=-0.2), xaxis_title="Internal Storage (GB)")

    camera_price_fig = px.scatter(df, x="primary_camera_rear", y="price", opacity=0.6, color_discrete_sequence=[ORANGE])
    camera_price_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=300, font=dict(family=FONT),
                                    xaxis_title="Rear Camera (MP)")

    battery_price_fig = px.scatter(df, x="battery_capacity", y="price", opacity=0.6, color_discrete_sequence=[RETAIN_GREEN])
    battery_price_fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), height=300, font=dict(family=FONT),
                                     xaxis_title="Battery Capacity (mAh)")

    validated_box = info_box("bi-patch-check-fill", "Validated Statistical Results (fixed, full 980-row population)", html.Div([
        html.Div(f"Price ↔ Rating correlation: r = {PHONES['price_rating_corr']:.3f} (weak positive)."),
        html.Div(f"Price by 5G — Welch t-test: t = {PHONES['welch_price_by_5g']['t']:.2f}, "
                 f"p = {PHONES['welch_price_by_5g']['p']:.2e} (5G phones are significantly pricier)."),
        html.Div("These tests run on the full, unfiltered dataset and don't recompute as you change the brand filter above.",
                  style={"color": "#8A8B8D", "marginTop": "4px"}),
    ]))

    return html.Div([
        kpis,
        dbc.Row([
            chart_card("bi-bar-chart-fill", "Average Price by Brand (top 15)", dcc.Graph(figure=brand_fig, config={"displayModeBar": False}), width=6),
            chart_card("bi-broadcast", "Price by 5G Availability", dcc.Graph(figure=price_5g_fig, config={"displayModeBar": False}), width=6),
        ]),
        dbc.Row([
            chart_card("bi-graph-up", "Price Distribution", dcc.Graph(figure=price_dist_fig, config={"displayModeBar": False}), width=6),
            chart_card("bi-star", "Rating vs. Price", dcc.Graph(figure=rating_price_fig, config={"displayModeBar": False}), width=6),
        ]),
        dbc.Row([
            chart_card("bi-memory", "RAM vs. Price", dcc.Graph(figure=ram_price_fig, config={"displayModeBar": False}), width=4),
            chart_card("bi-sd-card", "Storage vs. Price", dcc.Graph(figure=storage_price_fig, config={"displayModeBar": False}), width=4),
            chart_card("bi-camera-fill", "Rear Camera vs. Price", dcc.Graph(figure=camera_price_fig, config={"displayModeBar": False}), width=4),
        ]),
        dbc.Row([
            chart_card("bi-battery-full", "Battery Capacity vs. Price", dcc.Graph(figure=battery_price_fig, config={"displayModeBar": False}), width=12),
        ]),
        validated_box,
    ], id="phone-charts-container")


def layout(brands=None):
    return html.Div([controls(brands), charts(brands)])
