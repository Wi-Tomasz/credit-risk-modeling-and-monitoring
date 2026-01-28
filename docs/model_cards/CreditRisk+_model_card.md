# MODEL CARD — CREDITRISK+ (Portfelowy Model Ryzyka Kredytowego)
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW

## 1. Cel modelu
Model CreditRisk+ służy do estymacji rozkładu strat portfela kredytowego wynikających z wystąpienia defaultów, przy założeniu procesu Poissona z parametrami intensywności zależnymi od segmentów ryzyka. Jest to implementacja metody CreditRisk+ (Credit Suisse, 1997) dostosowana do danych klientów detalicznych banku.

Zakres zastosowań:
 - szacunek Economic Capital (EC),
 - obliczenie UL, VaR, Expected Shortfall dla portfela,
 - analiza koncentracji i ryzyka portfela,
 - alokacja kapitału ekonomicznego per segment,
 - testy stabilności i wrażliwości,
 - walidacja modeli PD/LGD/EAD.

Model funkcjonuje równolegle z modelami PD/LGD/EAD i wykorzystuje ich estymacje.

---

## 2. Use Test
Model jest aktywnie wykorzystywany w procesach operacyjnych:

### 2.1. Obszary wykorzystania
=====================================================================
|	Proces						|	Wykorzystanie modelu			|
|	ICAAP						|	EC = VaR99 – EL					|
|	Stress-testy				|	zmiana PD / CV / segmentów		|
|	Zarządzanie kapitałem		|	alokacja EC na segmenty			|
|	Ryzyko portfela				|	UL, VaR, ES, koncentracje		|
|	Monitoring					|	segmentacja PD i stabilność		|
=====================================================================

### 2.2. Wpływ na decyzje
 - Wyniki EC oraz VaR wpływają na wymogi ICAAP.
 - Analiza koncentracji pozwala na ustanawianie limitów i limitów sektorowych.
 - Udziały segmentów w UL determinują kierunki optymalizacji portfela.

### 2.3. Override Policy
Dotyczy parametrów PD/LGD/EAD wchodzących do modelu:
 - brak ręcznych korekt na poziomie segmentacji (wolumenowe grupowanie z PD),
 - możliwość korekty PD/LGD jedynie wg regulacji,
 - monitoring kwartalny spójności danych wejściowych.

---

## 3. Dane wejściowe

### 3.1. Źródła danych
Model korzysta z danych pochodzących z:
 - ecl_client – agregacja danych do poziomu klienta,
 - PD — kalibrowane 12M PD (PD_12m_cal),
 - LGD — kalibrowane,
 - EAD – suma ekspozycji klienta.

Segmentacja ryzyka tworzona jest z kwantyli PD_mean (5 segmentów).

### 3.2. Główne zmienne wejściowe
 - PD_mean – średnie kalibrowane PD klienta,
 - LGD_mean – średnia LGD klienta,
 - EAD_total – łączna ekspozycja,
 - Segment – wynik kwantylowej segmentacji,
 - λ (lambda) – oczekiwana liczba defaultów w segmencie,
 - CV – współczynnik zmienności intensywności,
 - α, β – parametry rozkładu Gamma dla λ,
 - avg_loss – średnia strata na default w segmencie.

### 3.3. Jakość danych
Weryfikacja zakresów:
 - brak wartości PD poza [0,1],
 - brak LGD poza [0,1],
 - EAD > 0 dla wszystkich obserwacji,
 - segmentacja równomierna (różnice <20%).

---

## 4. Metodyka

### 4.1. Główne komponenty modelu
 1. Segmentacja portfela (5 segmentów wg PD).
 2. Estymacja intensywności defaultów per segment:
    - λ = suma PD_mean klientów w segmencie
 3. Estymacja niepewności intensywności (rozklad Gamma):
    - CV segmentowy 0.1–0.5
    - α = 1/CV², β = λ/α
 4. Modelowanie liczby defaultów w segmencie:
    - λ_s ~ Gamma(α, β)
    - N_s ~ Poisson(λ_s)
 5. Straty portfela:
    - Loss_s = N_s × avg_loss_s
 6. Obliczenia końcowe:
    - EL, UL, VaR (95%, 99%), ES (99%), EC
 7. Alokacja kapitału:
    - marginalna UL na segment (kowariancja).

### 4.2. PGF + FFT
Model został rozszerzony o dokładną część PGF:
 - konwolucja rozkładów Poissona i Gamma w przestrzeni strat,
 - FFT przyspiesza obliczenia,
 - dwie niezależne metody: Monte Carlo i PGF (różnice <0.3%).
 
### 4.3. Stress-testy
Badane warianty:
 - zwiększenie PD o 20% / 40% / 60%,
 - zwiększenie CV o 50% (bardziej niestabilne segmenty),
 - redukcja liczby segmentów do 3 (koncentracja ryzyka).
 
---

## 5. Wyniki walidacji

### 5.1. Wyniki główne (Monte Carlo, 100 000 symulacji)
=============================================
|	Metryka			|	Wartość				|
|	EL				|	8 333 454 104 		|
|	UL				|	1 977 872 483 		|
|	VaR95			|	11 995 522 006		|
|	VaR99			|	14 183 078 016		|
|	ES99			|	15 388 468 219		|
|	EC				|	5 849 623 913 		|
=============================================

### 5.2. Wyniki PGF (FFT – closed form)
=============================================
|	Metryka			|	Wartość				|
|	EL				|	8 334 930 996 		|
|	UL				|	1 980 732 389 		|
|	VaR95			|	11 997 000 000		|
|	VaR99			|	14 177 000 000		|
|	ES99			|	15 426 746 755		|
=============================================	

Różnice MC vs PGF < 0.3% -> zgodność metod.

### 5.3. Wkład segmentów do ryzyka
Segment 4 (najwyższe PD) odpowiada za:
 - ~66% UL,
 - ~90% alokacji EC.

Segmenty 0–2 mają niewielki wkład w ryzyko (niski λ i avg_loss).

### 5.4. Test stabilności
Zmiana danych wejściowych:
 - VaR99 rel. SE ≈ 0.38%
 - EL i UL stabilne.

### 5.5. Stress-testy
=============================================
|	Scenariusz	|	ΔEL		|	ΔVaR99		|
|	+20% PD		|	+20.1%	|	+21.0%		|
|	+40% PD		|	+40.6%	|	+42.4%		|
|	CV×1.5		|	+0% EL	|	+15–22% VaR	|
=============================================
Model wrażliwy przede wszystkim na segmenty wysokiego ryzyka.

---

## 6. Ograniczenia modelu
Zgodnie z Rekomendacją W i charakterem CreditRisk+:
 - brak modelowania korelacji między klientami,
 - brak migracji ratingowych (tylko default),
 - strata deterministyczna per segment (avg_loss),
 - wyniki silnie zależą od segmentacji PD,
 - bias możliwy przy nierównomiernym rozkładzie EAD.

---

## 7. Ryzyko Modelu (Model Risk Assessment)
=============================================================
|	Obszar					|	Ocena						|
|	Ryzyko danych			|	Średnie						|
|	Ryzyko metodologiczne	|	Średnie						|
|	Ryzyko parametryzacji	|	Wysokie (segmentowe λ, CV)	|
|	Ryzyko implementacji	|	Niskie						|
|	Ryzyko operacyjne		|	Niskie						|
|	Use risk				|	Średnie						|
=============================================================	

Klasyfikacja: Medium–High Risk Model

---

## 8. Wersjonowanie i kontrola zmian
 - Model: CreditRiskPlus_v1.0
 - Segmentacja: segments_pd_q5_v1.npy
 - Metoda PGF: crplus_pgf_fft_v1.py
 - Monte Carlo: crplus_mc_v1.py
 - Język: Python 3.11
 - Bib.: numpy, scipy, pandas, numba
 - Repozytorium: GitHub
 
---

## 9. Rekomendacja Walidacji
Model: APPROVED (warunkowo)

Zalecenia:
 - doprecyzowanie CV per segment,
 - przetestowanie alternatywnych segmentacji (np. 7-klasowej),
 - dodanie heterogenicznych LGD (rozkłady),
 - walidacja PGF w ICAAP,
 - walidacja stress-testów kwartalnie.
 
 ---

## 10. Załączniki
 - Segmentowe λ / α / β / CV
 - Porównanie MC vs PGF
 - Rozkład strat portfela
 - Alokacja EC per segment
 - Wyniki stress-testów
 - Diagnostyka stabilności