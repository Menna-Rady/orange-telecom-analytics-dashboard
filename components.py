# =====================================================================
# components.py — reusable, page-agnostic UI builders.
# =====================================================================
from dash import html, dash_table
import dash_bootstrap_components as dbc

from theme import ORANGE, DARK, GREY, CARD_BG, CARD_BORDER, CHURN_RED, RETAIN_GREEN, MUTED


def kpi_card(icon_class, label, value, value_color=DARK, sub=None):
    body = [
        html.I(className=f"bi {icon_class}", style={"fontSize": "20px", "color": ORANGE, "marginBottom": "6px"}),
        html.Div(label, style={"fontSize": "11px", "color": GREY, "fontWeight": "500", "marginTop": "4px"}),
        html.Div(value, style={"fontSize": "24px", "fontWeight": "700", "color": value_color}),
    ]
    if sub:
        body.append(html.Div(sub, style={"fontSize": "10px", "color": MUTED}))
    return dbc.Card(
        dbc.CardBody(body),
        style={
            "backgroundColor": CARD_BG, "border": f"1px solid {CARD_BORDER}",
            "borderRadius": "8px", "height": "104px",
            "boxShadow": "0 1px 2px rgba(0,0,0,0.04)",
        },
    )


def chart_card(title_icon, title, graph, help_text=None, width=6):
    header_children = [
        html.I(className=f"bi {title_icon}", style={"marginRight": "6px", "color": ORANGE}),
        title + "  ",
    ]
    if help_text:
        header_children.append(html.Small(f"({help_text})", style={"color": GREY, "fontWeight": "400"}))
    return dbc.Col(
        dbc.Card([
            html.Div(header_children, style={"fontWeight": "600", "fontSize": "13px", "padding": "10px 14px 0 14px"}),
            graph,
        ], style={"border": f"1px solid {CARD_BORDER}", "borderRadius": "8px", "marginBottom": "16px"}),
        width=width,
    )


def section_header(icon_class, text):
    return html.Div([
        html.I(className=f"bi {icon_class}", style={"marginRight": "8px", "color": ORANGE}),
        html.Span(text, style={"fontWeight": "700", "fontSize": "16px", "color": DARK}),
    ], style={"borderLeft": f"4px solid {ORANGE}", "paddingLeft": "10px", "margin": "18px 0 10px 0"})


def info_box(icon_class, title, children):
    return html.Div([
        html.Div([html.I(className=f"bi {icon_class}", style={"marginRight": "6px"}), title],
                  style={"color": ORANGE, "fontWeight": "700", "marginBottom": "6px", "fontSize": "13px"}),
        children,
    ], style={"backgroundColor": CARD_BG, "border": f"1px solid {CARD_BORDER}",
              "borderLeft": f"4px solid {ORANGE}", "borderRadius": "4px",
              "padding": "14px 18px", "fontSize": "12px", "marginBottom": "16px"})


def stat_test_table(rows):
    """rows: list of dicts with keys matching the columns below."""
    columns = ["Test", "Dataset", "Variables", "H0", "H1", "Statistic", "p-value", "Alpha", "Decision", "Interpretation"]
    return dash_table.DataTable(
        columns=[{"name": c, "id": c} for c in columns],
        data=rows,
        style_table={"overflowX": "auto"},
        style_cell={"fontFamily": "Segoe UI, Arial, sans-serif", "fontSize": "11px",
                    "padding": "8px", "textAlign": "left", "whiteSpace": "normal", "height": "auto"},
        style_header={"backgroundColor": DARK, "color": "white", "fontWeight": "700"},
        style_data_conditional=[
            {"if": {"filter_query": "{Decision} contains 'Reject'"}, "color": RETAIN_GREEN, "fontWeight": "600"},
        ],
        style_cell_conditional=[{"if": {"column_id": "Interpretation"}, "minWidth": "220px"}],
    )


def data_table(df, page_size=10, style_extra=None):
    style_cell = {"fontFamily": "Segoe UI, Arial, sans-serif", "fontSize": "11px",
                  "padding": "6px 8px", "textAlign": "left"}
    if style_extra:
        style_cell.update(style_extra)
    return dash_table.DataTable(
        columns=[{"name": str(c), "id": str(c)} for c in df.columns],
        data=df.to_dict("records"),
        page_size=page_size,
        style_table={"overflowX": "auto"},
        style_cell=style_cell,
        style_header={"backgroundColor": DARK, "color": "white", "fontWeight": "700", "fontSize": "11px"},
        style_data={"border": f"1px solid {CARD_BORDER}"},
    )


def insight_card(finding, insight, meaning, evidence, recommendation):
    def row(label, text, color=DARK):
        return html.Div([
            html.Span(label, style={"fontWeight": "700", "color": ORANGE, "fontSize": "11px", "marginRight": "6px"}),
            html.Span(text, style={"fontSize": "12px", "color": color}),
        ], style={"marginBottom": "4px"})

    return dbc.Card(
        dbc.CardBody([
            row("FINDING:", finding),
            row("INSIGHT:", insight),
            row("BUSINESS MEANING:", meaning),
            row("EVIDENCE:", evidence, color=GREY),
            row("RECOMMENDATION:", recommendation, color=RETAIN_GREEN),
        ]),
        style={"border": f"1px solid {CARD_BORDER}", "borderRadius": "8px", "marginBottom": "12px",
               "borderLeft": f"4px solid {ORANGE}"},
    )


def calc_step(title, numerator_label, numerator, denominator_label, denominator, formula, result, interpretation):
    return dbc.Card(
        dbc.CardBody([
            html.Div(title, style={"fontWeight": "700", "color": DARK, "fontSize": "13px", "marginBottom": "8px"}),
            html.Div([
                html.Div(f"{numerator_label}: {numerator}", style={"fontSize": "12px"}),
                html.Div(f"{denominator_label}: {denominator}", style={"fontSize": "12px"}),
                html.Div(f"Formula: {formula}", style={"fontSize": "12px", "color": GREY, "marginTop": "4px"}),
                html.Div(f"Result: {result}", style={"fontSize": "16px", "fontWeight": "700", "color": ORANGE, "marginTop": "4px"}),
            ]),
            html.Hr(style={"margin": "8px 0"}),
            html.Div(f"Business interpretation: {interpretation}", style={"fontSize": "11px", "color": GREY}),
        ]),
        style={"border": f"1px solid {CARD_BORDER}", "borderRadius": "8px", "marginBottom": "12px"},
    )


def qa_item(question, answer):
    return html.Div([
        html.Div([html.I(className="bi bi-question-circle-fill", style={"marginRight": "6px", "color": ORANGE}),
                  html.B(question)], style={"fontSize": "12px", "marginBottom": "4px"}),
        html.Div(answer, style={"fontSize": "12px", "color": GREY, "marginLeft": "20px", "marginBottom": "12px"}),
    ])
