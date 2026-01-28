import pandas as pd
from data_loader import (
    load_monitoring_overview,
    load_pd_monitoring,
    load_drift_monitoring,
    load_ecl_monitoring,
    load_creditmetrics_monitoring,
    load_creditmetrics_tcopula_monitoring,
    load_creditriskplus_monitoring,
    load_cpv_monitoring,
    load_kmv_monitoring,
    extract_alerts
)

df_overview = load_monitoring_overview()
pd_df = load_pd_monitoring()
drift_df = load_drift_monitoring()
ecl_df = load_ecl_monitoring()
cm_df = load_creditmetrics_monitoring()
cm_t_df = load_creditmetrics_tcopula_monitoring()
crp_df = load_creditriskplus_monitoring()
cpv_df = load_cpv_monitoring()
kmv_df = load_kmv_monitoring()

alerts_df = pd.concat(
    [
        extract_alerts(df_overview, model_name="MRM Overview"),
        extract_alerts(pd_df, model_name="PD"),
        extract_alerts(drift_df, model_name="PD"),
        extract_alerts(ecl_df, model_name="ECL"),
        extract_alerts(cm_df, model_name="CreditMetrics"),
        extract_alerts(cm_t_df, model_name="CreditMetrics"),
        extract_alerts(crp_df, model_name="CreditRisk+"),
        extract_alerts(cpv_df, model_name="CreditPortfolioView"),
        extract_alerts(kmv_df, model_name="KMV / EDF"),
    ],
    ignore_index=True
)

alerts_df.to_csv("assets/alerts.csv", index=False)

print("alerts.csv generated in assets/")
