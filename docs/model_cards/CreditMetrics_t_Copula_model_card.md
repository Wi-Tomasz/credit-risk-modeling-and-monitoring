# MODEL CARD — CREDIT_METRICS (Portfelowa Symulacja Ryzyka Kredytowego)
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW

## 1. Cel modelu
Celem modelu jest estymacja rozkładu strat portfela kredytów detalicznych z wykorzystaniem rozszerzonego podejścia CreditMetrics z t-Copulą, które pozwala:
 - uwzględnić zależności kredytowe między klientami,
 - odzwierciedlić klastry strat i tail dependence,
 - policzyć VaR/ES, Unexpected Loss,
 - przeprowadzać stress-testy korelacji.

Model służy do oceny:
 - adekwatności kapitałowej,
 - stress testów,
 - risk appetite / limitowania portfelowego.

Zakres zgodny z Rekomendacją R/W KNF – zgodny z procesem MRM.

---

## 2. Use Test
Model jest używany do:
 - kalkulacji portfelowej UL i VaR(99.9%),
 - stress-testów korelacyjnych,
 - analizy koncentracji portfela,
 - porównywania PD indywidualnych vs. portfelowych,
 - tworzenia map ryzyka wg segmentów (income, region, employment).

---

## 3. Dane wejściowe
Źródło:
 - application_train.csv — cechy klienta
 - previous_application.csv — historia kredytowa
 - bureau / cc_balance / pos_cash — zachowania spłaty
 - TARGET — default (0/1)
 - EAD / LGD / segmentacja

Konwersja danych -> model ratingowy:
 - Obliczono PD indywidualne z modelu LightGBM.
 - Wprowadzono rating buckets (np. 10 lub 7 klas) wg kwantyli PD.
 - Migrowano PD -> rating -> macierz migracji.

Zmiennie dla sekcji copuli:
 - PD (po logit/LightGBM) -> skala [0,1]
 - Cecha segmentacyjna dla korelacji (np. dochód, wiek, employment)
 - EAD i LGD z danych/założeń

---

## 4. Metodyka t-Copuli (rdzeń modelu)

### 4.1. Konstrukcja ratingów
Podział PD na 7–10 klas:
=============================
|	Rating	|	Zakres PD	|
|	R1		|	0–0.5%		|
|	R2		|	0.5–1.5%	|
|	R3		|	1.5–3%		|
|	R4		|	3–6%		|
|	R5		|	6–12%		|
|	R6		|	12–20%		|
|	R7		|	>20%		|
=============================
Następnie policzono Transition Matrix na danych historycznych projektu.

### 4.2. Zależności – t-Copula

#### 4.2.1 Korelacje
W modelu przyjęto:
 - korelacje oparte na similarity features (np. income, employment type, skoring)
 - formuła shrinkage Ledoit-Wolf dla stabilności

*** R = (1 − 𝜆) R_emp + 𝜆I***

#### 4.2.2 Generowanie zależnych szoków
Zmienna latentna:

***T ~ t_v (0, R)***

Stopnie swobody ν = 4–7 — dobrane w walidacji.

Tail dependence:

***𝜆_U > 0 dla t-Copuli***

(zależność nie występuje w gaussian copuli)

#### 4.2.3 Mapping na rating migrations
Przy każdej symulacji:

1. generuje T ~ t_ν
2. przemapowuje na kwantyle N(0,1)
3. dopasowuje progi ratingowe (z macierzy migracji)
4. wyznacza rating końcowy
5. liczy stratę = EAD * LGD * 1{default}

#### 4.2.4 Wyjście modelu
 - Rozkład strat (10k–100k symulacji)
 - VaR(95, 99, 99.9)
 - Expected Shortfall
 - Unexpected Loss
 
---

## 5. Walidacja modelu

### 5.1. Testy zależności
 - porównanie korelacji empirycznych vs modelowych:
   - MSE < 0.02
 - tail dependence:
   - λ_emp ~ λ_model (tolerancja 20%)
   - Q–Q w ogonach

### 5.2. Backtesting VaR
Testy Kupieca i Christoffersen:
 - traffic_light: brak czerwonej strefy
 - długość sekwencji zgodna z Markov property

### 5.3. Kalibracja v
 - v = 3 -> nadmiernie tłusty ogon - odrzucone
 - v = 30 -> zbieżne do gaussian - też odrzucone
 - v = 5–7 -> optimum w walidacji

### 5.4. Stabilność modelu
 - PSI < 0.1 dla +3 miesięcy
 - korelacje po shrinkage stabilne

---

## 6. Ryzyka modelu (Model Risk)
Ryzyka:
 - niestabilność v w krótkich oknach
 - brak danych makro (model idiosynkratyczny)
 - heterogeniczność portfela retail
 - ryzyko błędnej segmentacji

Kontrole:
 - coroczne przeliczenie macierzy migracji
 - monitorowanie korelacji
 - porównanie tail fit przy każdej aktualizacji
 - wersjonowanie kodu i danych

---

## 7. Ograniczenia
Model nie uwzględnia:
 - dynamiki makroekonomicznej (dołączone w CPV),
 - korelacji zmieniających się w czasie,
 - efektów behavioural (prepayments).

Model zakłada:
 - stałe LGD,
 - jednostkową migrowalność wg ratingu.

Klasyfikacja: Medium Risk Model

---
## 8. Use Test
Model jest wykorzystywany wyłącznie do:
 - stress-testów,
 - oceny koncentracji.

Nie może być używany:
 - w decyzjach kredytowych,
 - do ustalania cen produktów.

---

## 9. Wersjonowanie i kontrola zmian
 - Model: CreditMetrics_t_Copulav1.0
 - Macierz przejść: transition_matrix_v1.npy
 - Symulacja Monte Carlo: creditmetrics_sim_v1.py
 - Język: Python 3.11
 - Bib.: numpy, pandas, numba, scipy
 - Repozytorium: GitHub 

---

## 9. Plan Monitoringu i Walidacji
Co miesiąc:
 - Indeks stabilności PSI
 - Porównanie korelacji

Co kwartał:
 - Stress test korelacyjny
 - Backtesting VaR(99)

Co rok:
 - Pełna rekalibracja
 - Przegląd MRM
 - Pełna walidacja niezależna
 
 ---
## 10. Załączniki
 - Macierz przejść
 - Wyniki stress-testów
 - Krzywe strat (histogram, KDE)
 - Alokacja EC per klient
 - Wyniki backtestingu VaR
 - Diagnostyka stabilności
