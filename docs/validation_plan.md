# Validation Plan – Modele ryzyka kredytowego

## 1. Cel dokumentu
Plan walidacji określa proces oceny jakości i adekwatności modeli ryzyka kredytowego stosowanych w banku/instytucji finansowej, w zgodzie z:
- **Rekomendacją W KNF** (zarządzanie ryzykiem modeli, governance, walidacja, monitoring).
- **Rekomendacją R KNF** (MSSF 9, staging, ECL).
- **Prawo bankowe (art. 128–137)** – wymogi dot. modeli ryzyka kredytowego i rezerw.
- **Dobrymi praktykami SR 11-7** – benchmark.

---

## 2. Zakres walidacji
Walidacji podlegają wszystkie modele zarejestrowane w **Model Inventory**:
- **PD / ECL (MSSF9)** – modele ML (LightGBM), logit, lifetime PD.
- **CreditMetrics** – ocena wpływu macierzy przejść i korelacji.
- **CreditRisk+** – rozkład strat, ryzyko koncentracji.
- **CreditPortfolioView (CPV)** – stres-testy makro.
- **KMV / EDF PoC** – distance-to-default.

---

## 3. Kryteria i metody walidacji

### 3.1. Dyskryminacja
- **AUROC** – min. 0.70 (alarm poniżej).  
- **GINI** – min. 0.30.  
- **KS (Kolmogorov-Smirnov)** – min. 0.25.  
- **F1 score** – przy zbalansowanym progu.  

### 3.2. Kalibracja
- **Brier Score** – max. 0.20.  
- **Calibration curves / Reliability plots** – ocena kalibracji PD.  
- **Hosmer-Lemeshow test** – brak istotnych odchyleń.  
- **Bias / Variance decomposition** – dla ECL.  

### 3.3. Stabilność i drift
- **PSI (Population Stability Index)** – alarm > 0.25.  
- **CSI (Characteristic Stability Index)** – monitoring cech.  
- **OOT (Out-of-Time test)** – porównanie PD na różnych okresach.  

### 3.4. Backtesting portfelowy
- **ECL vs straty zrealizowane** – porównanie biasu.  
- **VaR backtesting**:
  - Test Kupieca (czystość pokrycia).  
  - Test Christoffersena (brak klastrowania wyjątków).  

### 3.5. Stress-testy i wrażliwość
- **CPV** – scenariusze makro (bazowy, adverse, severe).  
- **CreditRisk+** – wpływ koncentracji i segmentacji.  
- **CreditMetrics** – wpływ korelacji.  

### 3.6. Explainability
- **SHAP values** – dla modeli ML (LightGBM).  
- **WoE/IV, współczynniki logitu** – dla regresji logistycznych.  

---

## 4. Częstotliwość walidacji
- **Walidacja pełna** – min. raz w roku.  
- **Monitoring** – kwartalny (AUROC, Gini, PSI, drift).  
- **Stress-testy** – kwartalne (zgodnie z ICAAP).  
- **Ad-hoc** – przy każdej istotnej zmianie modelu/danych.  

---

## 5. Progi alarmowe (Trigger Levels)

| Metryka                | Próg docelowy | Próg alarmowy  |
|------------------------|---------------|----------------|
| AUROC                  | ≥ 0.70        | < 0.65         |
| Gini                   | ≥ 0.30        | < 0.25         |
| KS                     | ≥ 0.25        | < 0.20         |
| Brier Score            | ≤ 0.20        | > 0.25         |
| PSI                    | ≤ 0.25        | > 0.25         |
| VaR exceptions (Kupiec)| ≤ 4/250       | > 4/250        |

---

## 6. Role i odpowiedzialność
- **Model Owner (Rozwój modelu)** – budowa i dokumentacja.  
- **Model Validator (Niezależna walidacja)** – testy i raport.  
- **Model Risk Committee** – akceptacja i decyzje o produkcji.  
- **Internal Audit** – ocena zgodności z prawem i regulacjami.  

---

## 7. Dokumentacja i raportowanie
- **Model Card** – karta modelu (cel, dane, metody, ograniczenia).  
- **Validation Report** – wyniki metryk, stress-testów, drift, backtesting.  
- **Monitoring Report** – kwartalne metryki stabilności i kalibracji.  
- **Model Inventory** – centralny rejestr z wersjami i statusami modeli.  

---

## 8. Eskalacja
- Modele, które nie spełniają progów alarmowych → eskalacja do Komitetu Ryzyka.  
- Wstrzymanie stosowania modelu w kalkulacjach rezerw (MSSF9), jeśli bias przekracza akceptowalne wartości.  

---

## 9. Podsumowanie
Plan walidacji zapewnia:
- Zgodność z regulacjami KNF (Rekomendacja W i R).  
- Spójność z wymogami prawa bankowego i MSSF 9.  
- Transparentność, powtarzalność i niezależność procesu walidacji.  
- Gotowość do audytu nadzorczego (KNF, audyt wewnętrzny, audyt zewnętrzny).  
