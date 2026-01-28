# Monitoring Summary – Credit Risk Models

**Projekt:** Credit Risk Modeling Portfolio  
**Okres monitoringu:** 2024Q3  
**Data przeglądu:** 2024-10-15  
**Jednostka:** Retail Credit Risk  
**Autor:** Anaityk Modeli Ryzyka  
**Rola:** Model Validation / Credit Risk Analyst  

---

## Monitoring Overview
- Model: MonitoringOverview
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- PD model version: lgbm_hybrid_v1
- Notebook: 00_monitoring_overview

### Status ogólny
- Wszystkie obszary monitoringu zostały przeanalizowane.
- Szczegółowe wyniki dostępne w dedykowanych notatnikach.

### Monitoring Areas
- **Dane / Drift (PSI)** | Status: OK | Brak istotnego driftu
- **Model PD – dyskryminacja** | Status: OK | Stabilna moc dyskryminacyjna
- **Model PD – kalibracja** | Status: OK | Brak istotnego biasu
- **ECL (IFRS 9)** | Status: WATCH | Umiarkowany bias – monitoring
- **Koncentracja portfela (HHI)** | Status: OK | Brak istotnej koncentracji

---

## Data Quality & Drift Monitoring
- Model: DataQualityAndDrift
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- PD model version: lgbm_hybrid_v1
- Notebook: 01_data_quality_and_drift

### Key Findings
- **PSI – PD** | Value: 0.00034508481245762066 | Status: OK | 
- **PSI – Macro (avg)** | Value: 0.7860781488289281 | Status: ACTION | 
- **Max PSI feature** | Value: 0.0010986625731179921 | Status: OK | 
- **Max missing delta** | Value: 0.005687925546774553 | Status: OK | 

---

## PD Model Monitoring – Performance, Calibration & Stability
- Model: PDModel
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- PD model version: lgbm_hybrid_v1
- Notebook: 02_pd_model_monitoring

### Overall Model Status
- **Status**: OK
- **Comment**: Model stabilny. Brak konieczności działań.

### Performance
- AUROC baseline: 0.8240
- AUROC monitoring: 0.8236
- AUROC drop: 0.0005
- KS statistic (monitoring): 0.4989

### Calibration
- Mean PD: 8.1617%
- Empirical DR: 8.0667%
- Relative PD bias: 1.18%
- Brier score: 0.064608

### Stability
- PSI (PD calibrated): 0.0003
- PSI (PD raw): 0.0005

### Use Test
- Model wykorzystywany w ECL IFRS9, stagingu, modelach portfelowych oraz stress-testach.

### Independence Statement
- Monitoring przeprowadzony niezależnie od procesu budowy modelu.
- Nie modyfikowano modelu ani danych wejściowych.

---

## ECL Monitoring (IFRS 9)
- Model: ECLModel
- Model version: ECL_IFRS9
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- PD model version: lgbm_hybrid_v1
- Notebook: 03_ecl_monitoring

### Executive Summary
- **Total ECL**: 8,337,429,918.45
- **ECL Bias (vs realized losses)**: -39.79%
- **PSI (ECL distribution)**: 0.000
- **KS statistic (ECL)**: 0.000
- **Stage 2 share**: 43.76%
- **HHI (concentration)**: 0.0000

### Overlay & Alerts
- Overlay recommended: True
  - Bias: TRIGGERED
  - PSI: OK
  - KS: OK
  - Concentration: OK
  - Stage2_share: TRIGGERED

### MRM Decision
- **Overall monitoring status**: ACTION
- **Final decision**: ECL – ACTION REQUIRED

---

## CreditMetrics – Monitoring modelu portfelowego
- Model: CreditMetrics
- Model version: v1.0
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- Materiality: High
- Monitoring frequency: Monthly / Quarterly
- PD model version: lgbm_hybrid_v1
- Notebook: 04_creditmetrics_monitoring

### Kluczowe miary ryzyka
- Expected Loss (EL): 11,360,767,761
- VaR 99%: 12,029,244,668
- Economic Capital (EC): 668,476,907

### Wyniki monitoringu
- Economic Capital status: **OK**
- VaR backtesting (Kupiec): **ACTION**
- Concentration (HHI): **OK**

### Monitoring status
- Overall status: **ACTION**
- Decision MRM: **ACTION REQUIRED**

### Decyzja MRM
- **ACTION REQUIRED**

### Use test & governance
- Model wykorzystywany do kalkulacji EC, oceny ryzyka portfelowego oraz benchmarkingu wobec CreditRisk+.
- Parametry PD, LGD i EAD pochodzą z zatwierdzonych modeli IFRS 9.

### Independence statement
Monitoring przeprowadzony niezależnie od procesu budowy i kalibracji modelu. Nie modyfikowano parametrów ani danych wejściowych.

---

## CreditMetrics t-Copula – Model Monitoring
- Model: CreditMetrics_tCopula
- Model version: v1.0
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- Materiality: High
- Monitoring frequency: Monthly / Quarterly
- PD model version: lgbm_hybrid_v1
- Notebook: 05_creditmetrics_t_copula_monitoring

### Monitoring Scope
- Stabilność wyników portfelowych (EL, VaR, EC)
- Struktura zależności (t-Copula)
- Tail risk i alokacja kapitału
- Zgodność metodologiczna

### Key Results
- **Portfolio Risk Level** | - EL / VaR / EC | - EL=35831694619.67, VaR99=55725599997.72, EC=19893905378.05 | - Status: ACTION |
 - **Dependence Structure** | - rho / nu | - rho=0.20, nu=5.0 | - Status: OK |
 - **Tail Risk** | - Visual Loss Distribution / QQ | - Visual check | - Status: OK |
 - **Capital Allocation** | - HHI / Effective N | - HHI=0.000, EN=6,869 | - Status: OK |
 - **ΔVaR QoQ** | - VaR99 change | - N/A | - Status: N/A |
 - **Governance** | - Use Test / Scope | - Economic Capital / Stress Testing | - Status: OK |
 
### Overall MRM Assessment
- STATUS: **ACTION**
- Decision MRM: **ACTION REQUIRED**
- Model pozostaje w użyciu bez ograniczeń.

---

## CreditRisk+ – Monitoring & Model Performance Review
- Model: CreditRiskPlus
- Model version: v1.0
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- Materiality: High
- Monitoring frequency: Monthly / Quarterly
- PD model version: lgbm_hybrid_v1
- Notebook: 06_creditriskplus_monitoring.ipynb
- Current status: **ACTION REQUIRED**

### Monitoring scope
- Portfolio loss distribution (EL / UL / VaR / ES)
- Methodological consistency (Monte Carlo vs PGF)
- Risk concentration and capital allocation
- Stability of portfolio parameters over time

### Key monitoring results
- **EL / UL sanity** | Status: ACTION | UL dodatnie
- **MC vs PGF consistency** | Status: OK | Max diff = 0.0%
- **Risk concentration (HHI)** | Status: ACTION | HHI = 0.205
- **VaR stability** | Status: N/A | ΔVaR99 = nan%

### Monitoring conclusion
Zidentyfikowano istotne problemy wymagające działań korygujących przed dalszym użyciem modelu.

---

## CreditPortfolioView – Monitoring stabilności i stress-testów makro
- Model: CreditPortfolioView
- Model version: v1.0
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- Materiality: Low
- Monitoring frequency: Monthly / Quarterly
- PD model version: lgbm_hybrid_v1
- Notebook: 07_cpv_monitoring.ipynb

### Status modelu
- **STATUS:** ACTION REQUIRED

### Stabilność parametrów makro
- **WATCH:** wykryto niestabilność parametrów:
  - unemployment_rate_lag1: value=-0.0011, p-value=0.3814
  - cpi_yoy_lag1: value=-0.0029, p-value=0.1732
  - ref_rate_lag1: value=0.3688, p-value=0.2400
  - gdp_growth_lag1: value=0.0383, p-value=0.8445

### Scenariusze makroekonomiczne
- Monotoniczność PD: OK
- Maksymalny mnożnik ECL vs base: 3.15

### Stabilność PD
- Średni shift PD: -2.79%

### Use Test
- Model wykorzystywany w stress-testach portfelowych, analizach scenariuszowych oraz wsparciu management overlay.
- Model nie jest używany do decyzji na poziomie klienta.

### Decyzja MRM
- STATUS: WATCH – wymagana analiza ad-hoc.

---

## KMV / EDF – Monitoring Modelu (PoC)
- Model: KMV
- Model version: v1.0
- Report date: 2025-12-31
- Report version: v1.0
- Data as of: 2025-01-31
- Materiality: High
- Monitoring frequency: Monthly / Quarterly
- PD model version: lgbm_hybrid_v1
- Notebook: 08_kmv_monitoring.ipynb
- Overall status: **OK**

### Scope
- Stabilność EDF
- Stabilność Distance-to-Default (DD)
- Porównanie EDF vs PD statystyczne
- Wpływ na ryzyko portfelowe (EL / UL / VaR)
- Koncentracja i alokacja kapitału

### Key Metrics
- Mean EDF: 0.3697%
- EDF p99: 2.6492%
- PSI EDF: 0.0001
- Mean DD: 3.64
- Spearman EDF vs PD: 0.996
- KS statistic EDF: 0.0033 (p=0.6413)
- EL (portfolio): 360,881,120
- UL (portfolio): 551,254,549
- VaR99 (portfolio): 2,759,598,151
- HHI capital allocation: 0.0000

### Interpretation
Nie stwierdzono istotnej degradacji EDF, stabilność portfelowa oraz koncentracja kapitału mieszczą się w przyjętych progach.

### Use Test
Model KMV (EDF) wykorzystywany jest wyłącznie do celów portfelowych, benchmarkingu i stress-testów. Nie jest stosowany do decyzji kredytowych na poziomie klienta.

### Limitations
- Brak danych rynkowych (akcje / obligacje)
- Dane syntetyczne / proxy
- Zastosowanie edukacyjne i PoC

### Governance
- Owner modelu: Credit Risk Analytics
- Monitoring: Model Risk Management
- Częstotliwość: kwartalna

---
