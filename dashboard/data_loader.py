import pandas as pd
from functools import lru_cache
from pathlib import Path
import yaml

BASE_PATH = Path("../data/processed")
REPORT_DATE = "2025-12-31"
THRESHOLD_PATH = Path("../config/thresholds_dash.yaml")

def extract_alerts(df, model_name=None):
    df = df.copy()

    if "Status" in df.columns:
        mask = df["Status"].isin(["ACTION", "WATCH"])
    elif "Overall_Status" in df.columns:
        mask = df["Overall_Status"].isin(["ACTION", "WATCH"])
    else:
        return df.iloc[0:0]

    alerts = df[mask]

    if model_name is not None:
        alerts["Model"] = model_name

    return alerts

@lru_cache()
def load_csv(filename: str):
    return pd.read_csv(BASE_PATH / filename)
   
def _filter_date(df: pd.DataFrame) -> pd.DataFrame:
    if "date" in df.columns:
        return df[df["date"] == REPORT_DATE]
    return df

# OVERVIEW
def load_monitoring_overview():
    return load_csv("MonitoringOverview_summary_v1.0.csv")

# PD
def load_pd_monitoring():
    return load_csv("PDModel_monitoring_summary_v1.0.csv")

def load_drift_monitoring():
    return load_csv("DataQualityAndDrift_summary_v1.0.csv")

# ECL
def load_ecl_monitoring():
    return load_csv("ecl_monitoring_summary_v1.0.csv")

# CREDITMETRICS
def load_creditmetrics_monitoring():
    return load_csv("CreditMetrics_monitoring_summary_v1.0.csv")

def load_creditmetrics_tcopula_monitoring():
    return load_csv("CreditMetrics_tCopula_monitoring_summary_v1.0.csv")

# CREDITRISK+
def load_creditriskplus_monitoring():
    return load_csv("creditriskplus_monitoring_summary_v1.0.csv")

# CPV
def load_cpv_monitoring():
    return load_csv("CreditPortfolioView_monitoring_summary_v1.0.csv")

# KMV
def load_kmv_monitoring():
    return load_csv("kmv_monitoring_audit_v1.0.csv")

# THRESHOLD
def load_thresholds():
    with open(THRESHOLD_PATH, "r") as f:
        return yaml.safe_load(f)

# PD RESULTS
def load_pd_results():
    df = load_csv("application_train_pd_12m_cal.csv")
    df["report_date"] = pd.to_datetime(df["report_date"])
    return df

# ECL / IFRS9
def load_ecl_results():
    return {
        "contract": _filter_date(load_csv("ecl_contract_level.csv")),
        "client": _filter_date(load_csv("ecl_client_level.csv")),
        "portfolio": _filter_date(load_csv("ecl_results.csv")),
        "percentiles": _filter_date(load_csv("ecl_percentiles.csv")),
        "mc_results": _filter_date(load_csv("ecl_mc_results.csv")),
        "mc_losses": _filter_date(load_csv("ecl_mc_losses.csv")),
    }

# CREDITMETRICS
def load_creditmetrics_results():
    return {
        "non_copula": {
            "summary": _filter_date(load_csv("cm_non_copula_results.csv")),
            "losses": _filter_date(load_csv("cm_non_copula_losses_mc.csv")),
            "capital_alloc": _filter_date(
                load_csv("cm_non_copula_capital_allocation_sample.csv")
            ),
            "percentiles": _filter_date(load_csv("cm_non_copula_percentiles.csv")),
            "transition": load_csv("cm_non_copula_transition_matrix.csv"),
        },
        "t_copula": {
            "summary": _filter_date(load_csv("cm_t_copula_results.csv")),
            "losses": _filter_date(load_csv("cm_t_copula_losses_mc.csv")),
            "capital_alloc": _filter_date(
                load_csv("cm_t_copula_capital_allocation_sample.csv")
            ),
            "percentiles": _filter_date(load_csv("cm_t_copula_percentiles.csv")),
            "params": load_csv("cm_t_copula_model_params.csv"),
        }
    }

# CREDITRISK+
def load_creditriskplus_results():
    return {
        "mc_summary": _filter_date(load_csv("crplus_results_mc.csv")),
        "pgf_summary": _filter_date(load_csv("crplus_results_pgf.csv")),
        "losses": _filter_date(load_csv("crplus_losses_mc.csv")),
        "segments": _filter_date(load_csv("crplus_segment_parameters.csv")),
        "capital_alloc": _filter_date(load_csv("crplus_capital_allocation_segments.csv")),
        "concentration": _filter_date(load_csv("crplus_concentration_metrics.csv")),
        "ul_contrib": _filter_date(load_csv("crplus_ul_contributions.csv")),
    }

# CPV
def load_cpv_results():
    return {
        "scenarios": _filter_date(load_csv("cpv_scenario_summary.csv")),
        "portfolio_metrics": _filter_date(load_csv("cpv_portfolio_metrics_base.csv")),
        "macro_params": _filter_date(load_csv("cpv_macro_model_parameters.csv")),
        "pd_stability": _filter_date(load_csv("cpv_pd_stability_base.csv")),
        "losses": _filter_date(load_csv("cpv_losses_base.csv")),
        "backtest_ts": _filter_date(load_csv("cpv_backtest_timeseries.csv")),
        "backtest_metrics": _filter_date(load_csv("cpv_backtest_metrics.csv")),
    }

# KMV
def load_kmv_results():
    return {
        "structural": _filter_date(load_csv("kmv_structural_results.csv")),
        "edf_mapping": _filter_date(load_csv("kmv_edf_client_mapping.csv")),
        "loss_dist": _filter_date(load_csv("kmv_loss_distribution.csv")),
        "portfolio_metrics": _filter_date(load_csv("kmv_portfolio_metrics.csv")),
        "capital_alloc": _filter_date(load_csv("kmv_capital_allocation.csv")),
        "pd_corr": _filter_date(load_csv("kmv_pd_edf_correlation.csv")),
    }
