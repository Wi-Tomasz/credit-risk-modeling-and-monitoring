# MODEL CARD — PD_12M (Probability of Default 12-months)
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW

## 1. Cel modelu
Model PD_12M estymuje 12-miesięczne prawdopodobieństwo defaultu klienta detalicznego, zgodnie z definicją defaultu MSSF9 oraz wytycznymi KNF.
Model jest przeznaczony do zastosowań:
 - estymacja PD_12m -> ECL Stage 1 (MSSF 9)
 - staging (S1 -> S2 - wzrost ryzyka kredytowego)
 - agregacja ryzyka kredytowego
 - stress-testy makroekonomiczne
 - analiza struktury portfela i koncentracji

---

## 2. Use Test (wymóg KNF – Rekomendacja R §6–§9)
Model jest aktywnie wykorzystywany w procesach operacyjnych:

### 2.1. Obszary wykorzystania
=================================================================================
|	Proces					|	Wykorzystanie modelu							|
|	Decyzje kredytowe		|	wspomaganie oceny ryzyka						|
|	ECL						|	PD_12m kalibrowany -> komponent ECL Stage 1		|
|	Staging					|	wzrost PD -> przesunięcie ekspozycji do Stage 2	|
|	Monitoring portfela		|	analizy cohort, drift, PSI, backtesting			|
|	ICAAP					|	stress-testy, analiza wrażliwości				|
=================================================================================

### 2.2. Wpływ na decyzje
- PD wpływa bezpośrednio na koszty ryzyka (ECL)
- PD wpływa na alokację kapitału ekonomicznego
- PD jest wykorzystywany w segmencie scoringowym do oceny ryzyka klientów

### 2.3. Override Policy
- Implementacja zgodna z Rekomendacją W
- decyzje mogą być korygowane przez analityka
- system zapisuje powód korekty
- udział override monitorowany kwartalnie

---

## 3. Dane wejściowe

### 3.1. Źródła danych
Model korzysta z application_train.csv z Home Credit (Kaggle):
 - 307 511 obserwacji
 - 124 kolumny

Typy danych:
=====================================
|	typ			|	liczba kolumn	|
|	float64		|	67				|
|	int64		|	41				|
|	object		|	16				|
=====================================

Obserwacje posiadają unikalny SK_ID_CURR (duplikaty = 0).
TARGET (default) ma 8,07% udziału.

### 3.2. Struktura cech
Kluczowe zmienne wejściowe (przykłady):
 - demograficzne: CODE_GENDER, DAYS_BIRTH, DAYS_EMPLOYED
 - finansowe: AMT_INCOME_TOTAL, AMT_CREDIT, AMT_ANNUITY
 - scoringowe: EXT_SOURCE_1/2/3
 - cechy nieruchomości: APARTMENTS_AVG itd.
 - zapytania kredytowe: AMT_REQ_CREDIT_BUREAU_
 - zmienne dokumentowe FLAG_DOCUMENT_

Cechy syntetyczne dodane w pipeline:
 - PD_12m_raw
 - PD_12m_cal (po kalibracji)

### 3.3. Missing Values
67 kolumn posiada brakujące wartości.
Najbardziej niekompletne:
=========================================================
|	zmienna						|	missing				|
|	COMMONAREA_AVG				|	214 865				|
|	COMMONAREA_MEDI				|	214 865				|
|	NONLIVINGAPARTMENTS_AVG		|	213 514				|
|	EXT_SOURCE_1				|	braki ~30%			|
|	OWN_CAR_AGE					|	~65% braków			|
=========================================================

Braki w zmiennych mieszkaniowych wynikają z niedostępności danych adresowych (obszary, w których klient nie posiada nieruchomości).

### 3.4. Anomalie danych
Problem DAYS_EMPLOYED = 365243
Interpretacja: kod dla „nie zatrudniony / brak danych”.

Rozkłady z mocnymi skośnościami
 - AMT_INCOME_TOTAL
 - AMT_CREDIT
 - AMT_ANNUITY

---

## 4. Metodyka

### 4.1. Model bazowy
LightGBM + Isotonic Regression (kalibracja hybrydowa)

Parametry:
 - n_estimators = 1200
 - learning_rate = 0.01
 - num_leaves = 63
 - max_depth = 10
 - subsample = 0.6
 - colsample_bytree = 0.7
 - scale_pos_weight – ratio klasy 0/1 (balansowanie)  

### 4.2. Podział danych
 - Train: 70%
 - Valid: 15%
 - Test: 15%
 - Stratification TARGET
 
 ### 4.3. Kalibracja
Hybrydowa:
 - iskonic regression dla głównego zakresu PD
 - linear blending dla wartości skrajnych (p>90 centyla)
 
---

## 5. Wyniki walidacji
Wyniki odpowiadają wymogom:
 - Rekomendacja W - testy statystyczne, stabilność
 - Rekomendacja R - kalibracja i backtesting dla MSSF9

### 5.1. Dyskryminacja
=========================================
|Metryka	|	Validation	|	Test	|
|AUROC		|	0.7649		|	0.7639	|
|Gini		|	0.528		|	0.528	|
|KS			|	0.395		|	0.394	|
=========================================

Wniosek: siła dyskryminacyjna solidna („medium risk segmentation”).

### 5.2. Kalibracja (Brier, HL test)
=================================================
|	Metryka			|	Validation	|	Test	|
|	Brier Score		|	0.0671		|	0.06745	|
=================================================
Hosmer–Lemeshow:
 - stat = 11.947
 - p-value = 0.1536 -> brak dowodów na niekalibrację

Wniosek: model dobrze dopasowany, stabilny.

### 5.3. Kalibracja decylowa (expected vs actual)
(średni PD vs faktyczny default rate)
Przykład:
=================================================
|	Decyl	|	Śr. PD	|	DR		|	Obs. PD	|
|	1		|	0.0113	|	0.0134	|	+0.0021	|
|	5		|	0.0474	|	0.0415	|	-0.0059	|
|	10		|	0.2749	|	0.2822	|	+0.0072	|
=================================================

Wniosek: kalibracja poprawna, lekkie niedoszacowanie w najgorszych decylach.

### 5.4. Stabilność (PSI)
PSI train→test = 0.0008647
Próg KNF (<0.1) -> spełniony, brak driftu.

### 5.5. Wyniki klasyfikacyjne (threshold 0.5)
Imbalanced data -> typowy niska recall klasy 1.
=========================================================
|	Accuracy	|	Precision	|	Recall	|	F1		|
|	0.92		|	0.54		|	0.026	|	0.05	|
=========================================================

Wniosek: wnioskowanie decyzyjne musi być oparte na PD, nie na progach klasyfikacji.

### 5.6. Interpretowalność (Explainability)
Wyniki SHAP:
 - num_EXT_SOURCE_3
 - num_EXT_SOURCE_2
 - num_EXT_SOURCE_1
 - num_AMT_GOODS_PRICE
 - num_AMT_CREDIT
są głównymi predyktorami.

---

## 6. Ograniczenia modelu
Zgodnie z Rekomendacją W:
 - Dane Kaggle nie są rzeczywistymi danymi banku.
 - Brak zmiennych makroekonomicznych (model point-in-time).
 - Brak historii MSSF9 staging -> regresja uproszczona.
 - Brak korekt eksperckich.
 - Model ML (LGBM) -> potencjalne ryzyko nadmiernej złożoności.

---

## 7. Ryzyko modelu (Model Risk Assessment)
=================================================================================
|	Obszar					|	Ocena											|
|	Ryzyko danych			|	Średnie											|
|	Ryzyko metodologiczne	|	Niskie–Średnie									|
|	Ryzyko wdrożeniowe		|	Niskie											|
|	Ryzyko operacyjne		|	Niskie											|
|	Use risk				|	Średnie (z uwagi na ML i kalibrację hybrydową)	|
=================================================================================

Całkowita klasyfikacja: Medium Risk Model  

---

## 8. Wersjonowanie i kontrola zmian
 - Model: PD_12M_v1.0
 - Pipeline zapisany: credit_pd_pipeline_calibrated.joblib
 - Kalibracja: iso_regression.pkl
 - Język: Python 3.11
 - Biblioteki: LightGBM, scikit-learn, SHAP
 - Kontrola wersji: GitHub  

---

## 9. Rekomendacja Walidacji
Model uznaje się za: APPROVED (warunkowo)
z zaleceniem:
 - monitorowanie PSI miesięczne
 - pełna rekalibracja po 12 miesiącach
 - wprowadzenie komponentu makroekonomicznego (CPV)
 
 ---
 ## 10. Załączniki
SHAP summary plot
calibration curve
decile tables
PSI table
confusion matrix
wykryte outliers
kod treningowy i inferencyjny
