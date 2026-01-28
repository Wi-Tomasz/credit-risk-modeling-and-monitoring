from dash import Dash, dcc, html, Input, Output, dcc
import pandas as pd
from data_loader import *
from layouts import *

app = Dash(__name__, suppress_callback_exceptions=True)
server = app.server

# LOAD MONITORING DATA
df_overview = load_monitoring_overview()
pd_df = load_pd_monitoring()
drift_df = load_drift_monitoring()
ecl_df = load_ecl_monitoring()
cm_df = load_creditmetrics_monitoring()
cm_t_df = load_creditmetrics_tcopula_monitoring()
crp_df = load_creditriskplus_monitoring()
cpv_df = load_cpv_monitoring()
kmv_df = load_kmv_monitoring()

# LOAD RESULTS DATA
pd_results = load_pd_results()
ecl_results = load_ecl_results()
cm_results = load_creditmetrics_results()
crp_results = load_creditriskplus_results()
cpv_results = load_cpv_results()
kmv_results = load_kmv_results()

# ALERTS
alerts_df = pd.read_csv("assets/alerts.csv")

app.layout = html.Div(
    [
        html.H1(
            "Credit Risk Models – Monitoring Dashboard",
            style={
                "fontFamily": "Verdana",
                "fontSize": "36px",
                "fontWeight": "bold",
                "color": "#373737",
                "marginBottom": "5px",
            },
        ),

        html.P(
            "Model Risk Management | IFRS 9 | Portfolio Risk | Stress Testing",
            style={
                "fontFamily": "Verdana",
                "fontSize": "14px",
                "color": "#777777",
                "marginBottom": "25px",
            },
        ),

        # MAIN SELECTOR
        dcc.Dropdown(
            id="main-section-selector",
            options=[
                {"label": "Model Monitoring", "value": "monitoring"},
                {"label": "Model Results", "value": "results"},
                {"label": "Alerts & Governance", "value": "alerts"},
            ],
            value="monitoring",
            clearable=False,
            style={
                "width": "420px",
                "marginBottom": "30px",
                "fontFamily": "Verdana",
            },
        ),

        html.Div(id="page-content"),
    ],
    style={"padding": "30px", "backgroundColor": "#F0F0F0"},
)

# CALLBACK – CONTENT ROUTER
@app.callback(
    Output("page-content", "children"),
    Input("main-section-selector", "value"),
)
def render_main_section(main_section):

    # MONITORING
    if main_section == "monitoring":
        return dcc.Tabs(
            value="overview",
            children=[
                dcc.Tab(
                    label="Overview",
                    children=[
                        global_status_banner(df_overview),
                        section(
                            "Monitoring Overview",
                            monitoring_table(df_overview, "Global Monitoring Status"),
                        ),
                    ],
                ),
                dcc.Tab(label="PD Model", children=[pd_layout(pd_df, drift_df)]),
                dcc.Tab(label="ECL / IFRS 9", children=[ecl_layout(ecl_df)]),
                dcc.Tab(label="CreditMetrics", children=[creditmetrics_layout(cm_df, cm_t_df)]),
                dcc.Tab(label="CreditRisk+", children=[creditriskplus_layout(crp_df)]),
                dcc.Tab(label="CPV", children=[cpv_layout(cpv_df)]),
                dcc.Tab(label="KMV", children=[kmv_layout(kmv_df)]),
            ],
        )

    # RESULTS
    if main_section == "results":
        return dcc.Tabs(
            value="pd",
            children=[
                dcc.Tab(
                    label="PD",
                    children=[
                        html.P(
                            "Analytical outputs from model runs: "
                            "loss distributions, capital metrics, stress scenarios.",
                            style={"fontSize": "14px", "color": "#555"},
                        ),
                        section(
                            "PD – Model Results",
                            monitoring_table(pd_results.head(15), "PD Sample Output"),
                        ),
                        section(
                            "PD Distribution",
                            histogram_chart(
                                pd_results,
                                column="PD_12m_cal",
                                title="Predicted PD Distribution"
                            )
                        )
                    ],
                ),
                dcc.Tab(
                    label="ECL",
                    children=[
                        section(
                            "ECL – Model Results",
                            monitoring_table(ecl_results["portfolio"], "ECL Metrics"),
                        ),
                        section(
                            "ECL 12m – Distribution (Contract Level)",
                            histogram_chart(
                                ecl_results["contract"],
                                column="ECL_12m_contract",
                                title="Rozkład strat na poziomie kontraktów (ECL 12m)"
                            )
                        ),
                    ],
                ),

                dcc.Tab(
                    label="CreditMetrics", 
                    children=[
                        section(
                            "CreditMetrics – Model Results",
                            creditmetrics_results_layout(cm_results)
                        ),
                        section(
                            "Loss Distribution (Monte Carlo)",
                            histogram_chart(
                                cm_results["non_copula"]["losses"],
                                column="portfolio_loss",
                                title="CreditMetrics – Loss Distribution"
                            )
                        ),
                        section(
                            "Loss Distribution (Monte Carlo)",
                            histogram_chart(
                                cm_results["t_copula"]["losses"],
                                column="portfolio_loss",
                                title="CreditMetrics t-Copula – Loss Distribution"
                            )
                        )
                    ]
                ),
                
                dcc.Tab(
                    label="CreditRisk+", 
                    children=[
                        section(
                            "CreditRisk+ – Model Results",
                            creditriskplus_results_layout(crp_results)
                        ),
                        section(
                            "Capital Allocation",
                            bar_chart(
                                crp_results["capital_alloc"],
                                x="Segment",
                                y="EC_alloc",
                                title="Capital Allocation by Segment"
                            )
                        )
                    ]
                ),
                
                dcc.Tab(
                    label="CPV", 
                    children=[
                        section(
                            "CPV – Model Results",
                            CPV_results_layout(cpv_results)
                        ),
                
                        section(
                            "Stress Scenario Comparison",
                            bar_chart(
                                cpv_results["scenarios"],
                                x="scenario",
                                y="ECL_portfolio",
                                title="CPV – Scenario Losses"
                            )
                        ),
                        
                        section(
                            "CPV – Time Comparison",
                            line_chart(
                                cpv_results["backtest_ts"],
                                x="application_q",
                                y="ECL_model_total",
                                title="ECL Over Time"
                            )
                        )
                    ]
                ),
                
                dcc.Tab(
                    label="KMV", 
                    children=[
                        section(
                            "KMV – Model Results",
                            KMV_results_layout(kmv_results),
                        ),
                        
                        section(
                            "Loss Distribution (Monte Carlo)",
                            histogram_chart(
                                kmv_results["loss_dist"],
                                column="loss",
                                title="KMV – Loss Distribution"
                            )
                        )
                    ]
                )
            ],
        )

    # ALERTS
    if main_section == "alerts":
        return html.Div([
            section(
                "Active Alerts (ACTION / WATCH)",
                html.Div([
                    monitoring_table(alerts_df, "Model Risk Alerts"),
                    download_button(),
                ]),
            ),
            html.P(
                "Alerts are aggregated from MonitoringOverview "
                "as the official MRM reporting layer.",
                "Models with ACTION status require remediation or overlay.",
                style={"fontSize": "13px", "color": "#555"},
            ),
        ])

if __name__ == "__main__":
    app.run(debug=True)