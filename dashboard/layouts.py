from dash import html, dash_table, dcc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_loader import load_thresholds

# STYLES

h2_style = {
    "fontFamily": "Verdana",
    "color": "#4F4F4F",
    "fontSize": "28px",
    "fontWeight": "bold",
    "marginBottom": "10px"
}

h3_style = {
    "fontFamily": "Verdana",
    "color": "#4F4F4F",
    "fontSize": "22px",
    "fontWeight": "bold",
    "marginBottom": "6px"
}

p_style = {
    "fontFamily": "Verdana",
    "color": "#5A5A5A",
    "fontSize": "14px",
    "marginBottom": "10px"
}

p1_style = {
    "fontFamily": "Verdana",
    "color": "#777777",
    "fontSize": "12px",
    "marginBottom": "10px",
    "marginTop": "10px"
}

# FORMATTERS

def format_value_column(df, precision=6):
    df = df.copy()

    if "Value" not in df.columns:
        return df

    def _format(x):
        if isinstance(x, (int, float)):
            return round(x, precision)
            
        if isinstance(x, str) and "%" in x:
            return x
            
        return x

    df["Value"] = df["Value"].apply(_format)
    return df

# STATUS / THRESHOLDS

thresholds = load_thresholds()

def compute_status(model, metric, value):
    try:
        rule = thresholds[model][metric]
    except KeyError:
        return "N/A"

    if value is None or pd.isna(value):
        return "N/A"

    if isinstance(value, str) and "%" in value:
        value = float(value.replace("%", "")) / 100

    ok = rule["ok"]
    watch = rule["watch"]
    direction = rule["direction"]

    if direction == "higher_is_better":
        return "OK" if value >= ok else "WATCH" if value >= watch else "ACTION"

    if direction == "lower_is_better":
        return "OK" if value <= ok else "WATCH" if value <= watch else "ACTION"

    return "N/A"

def status_style(status):
    return {
        "OK": {"color": "#5D9E60", "fontWeight": "bold"},
        "WATCH": {"color": "#D4A017", "fontWeight": "bold"},
        "ACTION": {"color": "#C9302C", "fontWeight": "bold"},
    }.get(status, {})

def status_icon(status):
    return {
        "OK": "✔ OK",
        "WATCH": "⚠ WATCH",
        "ACTION": "❌ ACTION",
    }.get(status, status)

# GLOBAL BANNER

def global_status_banner(df):
    col = "Status" if "Status" in df.columns else "Overall_Status"
    counts = df[col].value_counts().to_dict() if col in df.columns else {}

    ok = counts.get("OK", 0)
    watch = counts.get("WATCH", 0)
    action = counts.get("ACTION", 0)

    label = "OK"
    color = "#3C763D"
    backgroundColor = "#DFF0D8"

    if action > 0:
        label = "ACTION REQUIRED"
        color = "#A94442"
        backgroundColor = "#F2DEDE"
    elif watch > 0:
        label = "WATCH"
        color = "#8A6D3B"
        backgroundColor = "#FCF8E3"

    return html.Div(
        [
            html.H3(f"Overall MRM Status: {label}"),
            html.P(f"OK: {ok} | WATCH: {watch} | ACTION: {action}")
        ],
        style={
            "backgroundColor": backgroundColor,
            "color": color,
            "padding": "15px",
            "borderRadius": "6px",
            "marginBottom": "25px",
            "fontFamily": "Verdana"
        }
    )

# GENERIC UI COMPONENTS

def kpi_card(title, value, status):
    return html.Div(
        [
            html.P(title, style={"fontSize": "12px", "color": "gray"}),
            html.H3(value, style={"margin": "4px 0"}),
            html.P(status_icon(status), style=status_style(status)),
        ],
        style={
            "border": "1px solid #ddd",
            "borderRadius": "6px",
            "padding": "12px",
            "width": "200px",
            "display": "inline-block",
            "marginRight": "15px",
            "backgroundColor": "#ffffff",
            "boxShadow": "0px 0px 4px rgba(0,0,0,0.05)"
        }
    )

def section(title, content):
    return html.Div(
        [
            html.H3(title, style=h3_style),
            content
        ],
        style={
            "marginBottom": "40px",
            "backgroundColor": "#fafafa",
            "padding": "20px",
            "borderRadius": "6px"
        }
    )

def download_button():
    return html.A(
        "⬇ Download Alerts (CSV)",
        href="/assets/alerts.csv",
        download="alerts.csv",
        style={
            "display": "inline-block",
            "marginTop": "10px",
            "fontSize": "13px"
        }
    )

# TABLE COMPONENT

def monitoring_table(df, title=None, model_name=None):
    df = format_value_column(df, precision=6)

    if model_name and {"Metric", "Value"}.issubset(df.columns):
        df["Status"] = df.apply(
            lambda r: compute_status(model_name, r["Metric"], r["Value"]),
            axis=1
        )

    highlight_cols = [c for c in ["Status", "Overall_Status", "Value"] if c in df.columns]

    style_data_conditional = []
    for col in highlight_cols:
        for status, style in {
            "OK": {"backgroundColor": "#DFF0D8", "color": "#3C763D"},
            "WATCH": {"backgroundColor": "#FCF8E3", "color": "#8A6D3B"},
            "ACTION": {"backgroundColor": "#F2DEDE", "color": "#A94442"},
        }.items():
            style_data_conditional.append({
                "if": {"filter_query": f'{{{col}}} = "{status}"', "column_id": col},
                **style,
                "fontWeight": "bold"
            })

    return html.Div(
        [
            html.H3(title, style=h3_style) if title else None,
            dash_table.DataTable(
                data=df.to_dict("records"),
                columns=[{"name": c, "id": c} for c in df.columns],
                page_size=15,
                filter_action="native",
                sort_action="native",
                style_table={"overflowX": "auto"},
                style_cell={
                    "fontFamily": "Verdana",
                    "fontSize": "13px",
                    "padding": "8px",
                    "whiteSpace": "normal"
                },
                style_header={
                    "backgroundColor": "#f0f0f0",
                    "fontWeight": "bold",
                },
                style_data_conditional=style_data_conditional
            ),
        ],
        style={
            "marginBottom": "40px",
            "padding": "15px",
            "borderRadius": "8px",
            "backgroundColor": "#ffffff",
            "boxShadow": "2px 2px 5px rgba(0,0,0,0.1)"
        }
    )

# MODEL MONITORING LAYOUTS

def pd_layout(pd_df, drift_df):
    return html.Div([
        html.H2("PD Model – Monitoring", style=h2_style),
        html.Div([
            kpi_card("Gini", "0.46", "OK"),
            kpi_card("PSI (12m)", "0.18", "WATCH"),
            kpi_card("Calibration", "PASS", "OK"),
        ]),
        html.P("Use test: decyzje kredytowe, pricing, limity ryzyka.", style=p1_style),
        section("Performance & Calibration", monitoring_table(pd_df, model_name="PD")),
        section("Data Quality & Drift", monitoring_table(drift_df, model_name="PD")),
    ])

def ecl_layout(ecl_df):
    return html.Div([
        html.H2("ECL / IFRS 9 – Monitoring", style=h2_style),
        html.Div([
            kpi_card("Stage 2 Share", "14.2%", "WATCH"),
            kpi_card("Overlay", "ACTIVE", "WATCH"),
            kpi_card("Bias", "LOW", "OK"),
        ]),
        html.P("Use test: wpływ na odpisy MSSF 9 oraz raportowanie finansowe.", style=p1_style),
        section("ECL Monitoring Summary", monitoring_table(ecl_df, model_name="ECL"))
    ])

def creditmetrics_layout(cm_df, cm_t_df):
    return html.Div([
        html.H2("CreditMetrics – Portfolio Risk", style=h2_style),
        html.P("Use test: ICAAP, stress-testy portfelowe, alokacja kapitału.", style=p1_style),
        section("Standard", monitoring_table(cm_df, model_name="CreditMetrics")),
        section("t-Copula", monitoring_table(cm_t_df, model_name="CreditMetrics")),
    ])

def creditmetrics_results_layout(cm_results):
    return html.Div([
        section("Non-Copula – Portfolio Summary", monitoring_table(cm_results["non_copula"]["summary"])),
        section("Non-Copula – Loss Distribution (MC)", monitoring_table(cm_results["non_copula"]["losses"].head(15))),
        section("Non-Copula – Capital Allocation", monitoring_table(cm_results["non_copula"]["capital_alloc"].head(15))),
        section("Non-Copula – Percentiles", monitoring_table(cm_results["non_copula"]["percentiles"])),
        section("Non-Copula – Transition Matrix", monitoring_table(cm_results["non_copula"]["transition"])),
        section("t-Copula – Portfolio Summary", monitoring_table(cm_results["t_copula"]["summary"])),
        section("t-Copula – Capital Allocation", monitoring_table(cm_results["t_copula"]["capital_alloc"].head(15))),
        section("t-Copula – Loss Distribution (MC)", monitoring_table(cm_results["t_copula"]["losses"].head(15))),
        section("t-Copula – Percentiles", monitoring_table(cm_results["t_copula"]["percentiles"])),
        section("t-Copula – Model Parameters", monitoring_table(cm_results["t_copula"]["params"])),
    ])

def creditriskplus_layout(crp_df):
    return html.Div([
        html.H2("CreditRisk+", style=h2_style),
        html.P("Use test: kapitał ekonomiczny, koncentracja, dywersyfikacja portfela.", style=p1_style),
        section("Monitoring Summary", monitoring_table(crp_df, model_name="CreditRisk+")),
    ])

def creditriskplus_results_layout(crp_results):
    return html.Div([
        section("MC Summary", monitoring_table(crp_results["mc_summary"])),
        section("Capital Allocation", monitoring_table(crp_results["capital_alloc"])),
        section("Concentration", monitoring_table(crp_results["concentration"])),
        section("PFG Summary", monitoring_table(crp_results["pgf_summary"])),
        section("MC Losses", monitoring_table(crp_results["losses"].head(15))),
        section("Segment Parameters", monitoring_table(crp_results["segments"])),
        section("UL Contributions", monitoring_table(crp_results["ul_contrib"])),
    ])

def cpv_layout(cpv_df):
    return html.Div([
        html.H2("CreditPortfolioView – Stress Testing", style=h2_style),
        html.P("Use test: stress-testy regulacyjne i makroekonomiczne.", style=p1_style),
        section("Monitoring Summary", monitoring_table(cpv_df, model_name="CreditPortfolioView")),
    ])

def CPV_results_layout(cpv_results):
    return html.Div([
        section("Scenarios Summary", monitoring_table(cpv_results["scenarios"])),
        section("Base Scenario Metrics", monitoring_table(cpv_results["portfolio_metrics"])),
        section("Macro Model Parameters", monitoring_table(cpv_results["macro_params"])),
        section("Base Scenario PD Stability", monitoring_table(cpv_results["pd_stability"].head(15))),
        section("Base Scenario Losses", monitoring_table(cpv_results["losses"].head(15))),
        section("CPV Backtest Timeseries", monitoring_table(cpv_results["backtest_ts"].head(15))),
        section("CPV Backtest Metrics", monitoring_table(cpv_results["backtest_metrics"])),
    ])

def kmv_layout(kmv_df):
    return html.Div([
        html.H2("KMV / EDF – Proof of Concept", style=h2_style),
        html.P("Use test: eksperymentalna walidacja strukturalnego podejścia do PD.", style=p1_style),
        section("Monitoring & Audit", monitoring_table(kmv_df, model_name="KMV / EDF")),
    ])

def KMV_results_layout(kmv_results):
    return html.Div([
        section("KMV Structural Results", monitoring_table(kmv_results["structural"].head(15))),
        section("KMV/EDF Client Mapping", monitoring_table(kmv_results["edf_mapping"].head(15))),
        section("Loss Distribution", monitoring_table(kmv_results["loss_dist"].head(15))),
        section("Portfolio Metrics", monitoring_table(kmv_results["portfolio_metrics"])),
        section("Capital Allocation", monitoring_table(kmv_results["capital_alloc"].head(15))),
        section("KMV PD EDF Correlation", monitoring_table(kmv_results["pd_corr"])),
    ])
    
# CHARTS
def histogram_chart(df, column, title, nbins=50):
    fig = px.histogram(
        df,
        x=column,
        nbins=nbins,
        title=title,
        color_discrete_sequence=["#989898"],
        opacity=0.85
    )
    fig.update_layout(
        template="plotly_white",
        height=350,
        margin=dict(l=20, r=20, t=40, b=20),
        font=dict(
            family="Verdana",
            size=13,
            color="#373737"
        ),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E0E0E0",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E0E0E0",
        zeroline=False
    )
    return dcc.Graph(figure=fig)

def bar_chart(df, x, y, title):
    fig = px.bar(
        df,
        x=x,
        y=y,
        title=title,
        color_discrete_sequence=["#989898"],
    )
    fig.update_layout(
        template="plotly_white",
        height=350,
        margin=dict(l=20, r=20, t=40, b=20),
        font=dict(
            family="Verdana",
            size=13,
            color="#373737"
        ),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E0E0E0",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E0E0E0",
        zeroline=False
    )
    return dcc.Graph(figure=fig)

def line_chart(df, x, y, title):
    fig = px.line(
        df,
        x=x,
        y=y,
        title=title,
        color_discrete_sequence=["#989898"],
    )
    fig.update_layout(
        template="plotly_white",
        height=350,
        margin=dict(l=20, r=20, t=40, b=20),
            font=dict(
            family="Verdana",
            size=13,
            color="#373737"
        ),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E0E0E0",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E0E0E0",
        zeroline=False
    )
    
    fig.update_traces(
    line=dict(width=3),
    mode="lines+markers",
    marker=dict(size=6)
    )

    return dcc.Graph(figure=fig)

