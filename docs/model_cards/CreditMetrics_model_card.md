# MODEL CARD — CREDIT_METRICS (Portfelowa Symulacja Ryzyka Kredytowego)
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW

## 1. Cel modelu
Model CreditMetrics służy do estymacji strat portfelowych wynikających z migracji ratingowych i defaultów ekspozycji kredytowych. Model jest zaadaptowaną implementacją metody CreditMetrics (JP Morgan, 1997) na danych klientów detalicznych, gdzie ratingi są generowane z PD.

Zakres zastosowań:
 - szacunek Economic Capital (EC)
 - estymacja Unexpected Loss (UL) oraz portfelowych VaR i ES
 - alokacja kapitału ekonomicznego per klient/segment
 - stress-testy
 - analiza stabilności i ryzyka koncentracji
 - kontrola jakości macierzy przejść

Model funkcjonuje równolegle z PD / LGD / EAD i wykorzystuje ich estymację.

---

## 2. Use Test
Model jest aktywnie wykorzystywany w procesach operacyjnych:

### 2.1. Obszary wykorzystania
=========================================================================
|	Proces					|	Wykorzystanie modelu					|
|	ICAAP					|	EC = VaR99 – EL							|
|	Stress-testy			|	scenariusze mild, severe				|
|	Zarządzanie kapitałem	|	alokacja EC per klient/segment			|
|	Ryzyko portfela			|	UL, korelacje, koncentracje				|
|	Monitoring				|	macierz przejść, PD -> rating mapping	|
=========================================================================

### 2.2. Wpływ na decyzje
 - EC wpływa na wymogi kapitałowe.
 - Migracje ratingowe wpływają na oszacowania UL i VaR.
 - Wyniki symulacji służą do decyzji o koncentracjach i limitach.

### 2.3. Override Policy
Dotyczy ratingów pochodnych z PD:
 - rating może być korygowany tylko na podstawie wyjątkowych przypadków,
 - reguła override zapisywana,
 - monitoring kwartalny udziału override.

---

## 3. Dane wejściowe

### 3.1. Źródła danych
Model korzysta z danych pochodzących z:
 - ecl_client – agregacje na poziomie klienta (PD_mean, LGD_mean, EAD_total).
 - PD wygenerowane z modelu ML (PD_12M).
 - Z PD tworzony jest rating (AAA–D).
 - Początkowa macierz przejść BIS -> skalowana/kalibrowana do portfela.

### 3.2. Główne zmienne wejściowe
 - Główne zmienne wejściowe
 - PD_mean — średnie PD klienta
 - LGD_mean — średnia LGD
 - EAD_total — łączna ekspozycja
 - Rating — wynik mapowania PD→rating
 - Macierz przejść — macierz 8×8 po kalibracji

PD -> rating (kwantyle portfela):
 - AAA: 0–5%
 - AA: 5–10%
 - A: 10–20%
 - BBB: 20–40%
 - BB: 40–60%
 - B: 60–80%
 - CCC: 80–95%
 - D: 95–100%

Rozkład ratingów portfela:
 - AAA: 5%
 - AA: 8%
 - A: 7%
 - BBB: 20%
 - BB: 23%
 - B: 18%
 - CCC: 13%
 - D: 5%
 
### 3.3. Jakość danych
Braki: brak braków w PD_mean / EAD_total / LGD_mean.
PD i LGD w poprawnym zakresie (0–1).

---

## 4. Metodyka

### 4.1. Główne komponenty modelu
1. Mapowanie PD -> rating (8 klas AAA–D).
2. Macierz przejść (BIS) -> kalibracja do portfela, aby zapewnić zgodność default rate.
3. Symulacja Monte Carlo strat portfela:
  - N_SIM = 1000
  - każda iteracja: losowanie migracji ratingowych -> strata = LGD∙EAD dla defaultów
  - implementacja zoptymalizowana (Numba)
4. Obliczenia:
  - EL (Expected Loss)
  - UL (σ strat)
  - VaR (95%, 99%)
  - ES (99%)
  - Economic Capital (EC = VaR99 − EL)
  - alokacja kapitału ekonomicznego (Marginal UL)

### 4.2. Walidacja macierzy przejść
 - kalibracja PD per rating,
 - normalizacja wierszy,
 - testy chi-kwadrat potwierdzają zgodność -> p-value = 1.00,
 - brak rozbieżności strukturalnych.
 
 ### 4.3. Stress-testy
Zmieniane parametry PD i macierzy:
 - scenariusz mild (+~18%),
 - scenariusz severe (+~50%).
 
---

## 5. Wyniki walidacji

### 5.1. Wyniki główne (sample 10 000 klientów)
=============================================
|	Metryka				|	Wartość			|
|	EL					|	368 936 723		|
|	UL					|	9 389 067		|
|	VaR95				|	385 114 575		|
|	VaR99				|	390 981 883		|
|	ES99				|	394 663 682		|
|	EC = VaR99 − EL		|	22 045 160		|
=============================================

### 5.2. Wyniki przeskalowane do pełnego portfela (307 511 klientów)
=================================================
|	Metryka				|	Wartość (scaled)	|
|	EL					|	11 345 210 062		|
|	VaR95				|	11 842 696 797		|
|	VaR99				|	12 023 122 996		|
|	ES99				|	12 136 342 362		|
|	EC					|	677 912 934			|
=================================================

### 5.3. Migracje ratingowe – macierz empiryczna (symulacja)
(spójna z macierzą modelu)
 - Default rate rośnie w dół ratingów:
   AAA 0% -> ... -> CCC 19% -> D 100%
 - Monotoniczność zachowana.

### 5.4. Kalibracja Expected Loss
Średni bias EL = 28.83%, głównie przez segmenty AAA–BBB (niższy DR w danych).
BB, B, CCC dobrze dopasowane.

### 5.5. Testy VaR (Backtesting)
VaR 95%
 - Przekroczenia: 11/250
 - Test Kupca: p = 0.657
 -> OK

VaR 99%
 - Przekroczenia: 2/250
 - Test Kupca: p = 0.742
 -> OK

Basel Traffic Light
 - 95% → zielona
 - 99% → zielona

Model przechodzi wszystkie testy.

### 5.6. Stress-testy
=====================================================
|	Scenariusz	|	ΔEL		|	ΔVaR99	|	ΔES99	|
|	Mild		|	+17.9%	|	+18.2%	|	+18.1%	|
|	Severe		|	+49.7%	|	+50.1%	|	+50.1%	|
=====================================================
Model odpowiednio reaguje na stres.

### 5.7 Krótkoterminowa replikacja
Stabilność EL/UL:
 - ΔEL = 194 760
 - ΔUL = 356 377
 -> bardzo stabilne.

---

## 6. Ograniczenia modelu
Zgodnie z Rekomendacją W:
 - Ratingi nie pochodzą z modeli ratingowych banku, lecz z mapowania PD->rating.
 - Brak komponentu korelacyjnego między klientami (CreditMetrics zakłada korelacje aktywów).
 - Niska interpretowalność zachowania macierzy przejść w danych retail.
 - EAD i LGD są uśrednianie – brak dystrybucji parametrów.
 - Bias EL na wysokich ratingach (AAA–BBB).
 - Brak modelowania recovery distribution.

---

## 7. Ryzyko Modelu (Model Risk Assessment)
=====================================================================
|	Obszar							Ocena							|
|	Ryzyko danych					Średnie							|
|	Ryzyko metodologiczne			Średnie							|
|	Ryzyko parametryzacji			Średnie–wysokie (rating z PD)	|
|	Ryzyko implementacji			Niskie							|
|	Ryzyko operacyjne				Niskie							|
|	Use risk						Średnie							|
=====================================================================	

Klasyfikacja: Medium Risk Model

---

## 8. Wersjonowanie i kontrola zmian
 - Model: CreditMetrics_v1.0
 - Macierz przejść: transition_matrix_v1.npy
 - Symulacja Monte Carlo: creditmetrics_sim_v1.py
 - Język: Python 3.11
 - Bib.: numpy, pandas, numba, scipy
 - Repozytorium: GitHub 

---

## 9. Rekomendacja Walidacji
Rekomendacja Walidacji
Model: APPROVED (warunkowo)
Zalecenia:
 - poprawa kalibracji EL (szczególnie wysokie ratingi),
 - dodanie komponentu korelacji portfelowej,
 - segmentacja klienta,
 - przegląd macierzy przejść co 6 miesięcy.
 
 ---
## 10. Załączniki
 - Empiryczna macierz przejść
 - Calibration bias tables
 - Wyniki stress-testów
 - Krzywe strat (histogram, KDE)
 - Alokacja EC per klient
 - Wyniki backtestingu VaR
 - Diagnostyka stabilności (KS, AD, Spearman)
