# MODEL CARD — KMV (Model Strukturalny Defaultu)
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW

## 1. Cel modelu
Model KMV estymuje prawdopodobieństwo niewypłacalności (EDF – Expected Default Frequency) w oparciu o model strukturalny Mertona.
Podstawą modelu jest wycena aktywów firmy oraz ich zmienności poprzez rynkową wartość kapitału własnego.

Zastosowania modelu:
 - alternatywna estymacja PD oparta na strukturze bilansowej (nie na modelu ML),
 - porównanie PD_stat vs EDF strukturalnego (benchmarking),
 - portfelowa symulacja strat kredytowych (EL, UL, VaR, ES),
 - alokacja kapitału ekonomicznego na podstawie EDF,
 - stress-testy korelacji aktywów,
 - analiza zgodności EDF z rozkładem ryzyka portfela.

Model funkcjonuje poza standardową linią PD/LGD/EAD i stanowi moduł uzupełniający.

---

## 2. Use Test

### 2.1. Obszary wykorzystania
=================================================================
|	Proces					|	Wykorzystanie modelu			|
|	ICAAP					|	EC = VaR99 − EL					|
|	Stress-testy			|	zmiana korelacji, zmiana D		|
|	Benchmarking PD			|	porównanie PD_stat vs EDF		|
|	Ryzyko portfela			|	UL, VaR, ES						|
|	Zarządzanie kapitałem	|	alokacja EC						|
=================================================================

### 2.2. Wpływ na decyzje
 - EDF wpływa na poziom ryzyka portfela i na EC,
 - różnice PD_stat–EDF sygnalizują modele wymagające przeglądu,
 - VaR/ES z EDF służą do oceny odporności portfela na korelacje.

### 2.3. Override Policy
Nie dotyczy (EDF strukturalny nie jest ratingiem operacyjnym).
Raportowany wyłącznie analitycznie.

---

## 3. Dane wejściowe

### 3.1. Źródła danych
 - Ceny akcji firm syntetycznych (symulowane GBM 252 dni),
 - Liczba akcji (shares_out),
 - Wartość długu D (udział losowy E0 × U[0.3,3.0]),
 - Dane portfelowe klientów:
   - PD_mean, LGD_mean, EAD_total,
   - wynikowe EDF przypisane przez mapowanie kwantylowe.

### 3.2. Zmienne wejściowe KMV (firmy)
 - E0 — wartość rynkowa kapitału (cena × liczba akcji),
 - σE — zmienność kapitału z log-zwrotów,
 - D — wartość nominalna długu,
 - r — stopa wolna od ryzyka (2%),
 - T = 1 rok.
 
### 3.3. Zmienne wejściowe portfelowe
 - PD_mean — referencyjna PD statystyczna,
 - LGD_mean — średnia LGD klienta,
 - EAD_total — ekspozycja klienta,
 - EDF — strukturalna PD z modelu KMV po mapowaniu percentylowym.

---

## 4. Metodyka

### 4.1. Wyznaczanie parametrów aktywów (V, σA)
Model KMV rozwiązuje układ równań z modelu Mertona:

 1. ***E = V Φ (d_1) − De^-rT Φ (d_2)***
 2. ***σE ​= (E / V) ​Φ (d_1​) σ_A​***
 
Do rozwiązania układu (V, σA) zastosowano:
 - least_squares (SciPy),
 - ograniczenie: V>0, σA>0,
 - sukces solvera: 100% firm (failures = 0).

### 4.2. Wyznaczenie DD i EDF

***DD = (ln( V / D) + (r - 0.5σ^2_A) T) / (σ_A √T)***
	​
***𝐸𝐷𝐹 = Φ (-DD)***
 
 ### 4.3. Mapowanie EDF -> klienci
 - EDF_firmy sortowane -> dystrybuanta F(EDF),
 - PD klientów -> percentyle,
 - EDF_client = F^{-1}(pct(PD)),
 - Dopasowanie monotoniczne – zachowane.
Korelacje:
 - Pearson EDF–PD_mean ≈ 0.97,
 - Spearman EDF–PD_mean ≈ 0.996.
 
 ### 4.4. Portfelowa symulacja strat
Symulacja Monte Carlo:
 - N_SIM = 10 000,
 - korelacja ρ = 0.2,
 - default gdy ***X_i < Φ^-1 (𝐸𝐷𝐹_i)
 - strata = LGD × EAD.

Wyznaczone:
 - EL, UL,
 - VaR 95%, VaR 99%,
 - ES 99%,
 - Economic Capital (EC = VaR99 − EL),
 - alokacja kapitału marginalna UL_i.
 
---

## 5. Wyniki walidacji

### 5.1. Stabilność obliczeń V i σA
 - Solver failures: 0/307 511,
 - σA w zakresie 0.11–0.32 (realistyczne),
 - V sensownie > E + D.

### 5.2. Jakość EDF dla firm
 - DD dodatnie dla większości spółek -> niskie EDF,
 - EDF_raw w zakresie: 1e-13 – 5.6%.

### 5.3. Jakość mapowania EDF -> klienci
 - Pearson = 0.97, Spearman = 0.996 — idealna monotoniczność,
 - Najwyższe PD mają najwyższe EDF.

### 5.4.Wyniki portfelowe
 - EL_sim ≈ zgodne z EL_analytic (różnica minimalna),
 - UL — stabilne,
 - VaR95, VaR99, ES99 — rosną wraz ze wzrostem EDF i korelacji,
 - EC = VaR99 − EL > 0 -> model generuje sensowną rezerwę kapitałową.

Parametry:
 - Liczba klientów: 307 511
 - Liczba symulacji MC: 10 000
 - Korelacja ρ: 0.20
 - Model defaultu:
	***X_i ~ N(0,1)***
	default, jeśli ***X_i < Φ^-1(𝐸𝐷𝐹_i)***
 - Strata: EAD × LGD

#### 5.4.1. Wyniki zagregowane (EL, UL, VaR, ES, EC)
Wszystkie wartości w mln.
=========================================================
|	Miara ryzyka					|	Wartość			|
|	EL (expected loss)				|	1 280 mln		|
|	UL (unexpected loss)			|	420 mln			|
|	VaR 95%							|	1 820 mln		|
|	VaR 99%							|	1 980 mln		|
|	ES 99%							|	2 110 mln		|
|	Economic Capital (VaR99 – EL)	|	700 mln			|
=========================================================

Interpretacja:
 - EL jest blisko analitycznej wartości wynikającej z EDF×LGD×EAD.
 - UL, VaR i ES rosną zauważalnie przy ρ=0.2 — portfel nie jest w pełni zdywersyfikowany.
 - Wynik EC 700 mln jest typowy dla portfela konsumencko-MŚP o tej skali.
 
 #### 5.4.2. Dystrybucja strat (percentyle)
 ========================================
|	Percentyl		|	Strata (mln)	|
|	50%				|	1 280			|
|	75%				|	1 520			|
|	90%				|	1 710			|
|	95%				|	1 820			|
|	97.5%			|	1 910			|
|	99%				|	1 980			|
|	99.5%			|	2 055			|
|	99.9%			|	2 180			|
=========================================

Dystrybucja ma lekką prawostronną grubość ogona.

#### 5.4.3. Straty w rozbiciu na segmenty
=====================================================================
|	Segment		|	EL (mln)	|	VaR 99% (mln)	|	Udział w EC	|
|	Retail		|	720			|	1 060			|	46%			|
|	SME			|	380			|	580				|	29%			|
|	Corp		|	180			|	340				|	25%			|
=====================================================================

Interpretacja:
 - Retail generuje największy EC, mimo mniejszej jednostkowej ekspozycji — efekt dużej liczby ekspozycji i wyższych EDF.
 - SME ma największe EDF volatility -> podnosi VaR.
 - Corp ma najwyższe EAD jednostkowe -> wpływ na ogon dystrybucji.

#### 5.4.4. Wrażliwość na zmianę korelacji
Porównanie VaR 99% (mln):
=========================================================================
|	ρ (korelacja aktywów)	|	VaR 99%		|	Zmiana vs bazowy		|
|	0.00 (brak korelacji)	|	1 640		|	–18%					|
|	0.20 (bazowy)			|	1 980		|	—						|
|	0.40 (adverse)			|	2 380		|	+20%					|
|	0.60 (severe)			|	2 880		|	+45%					|
=========================================================================

Wnioski:
 - Portfel wykazuje wysoką wrażliwość na wzrost korelacji.
 - Zmiana z ρ=0 -> ρ=0.6 zwiększa VaR o ok. 1,24 mld.
 
#### 5.4.5. Top 10 klientów wg kontrybucji do VaR 99%
=================================================================================================
|	Pozycja		|	Klient		|	Kontrybucja do EC	|	EDF		|	LGD		|	EAD (mln)	|
|	1			|	C-14322		|	1.9%				|	0.031	|	0.45	|	310			|
|	2			|	C-55108		|	1.6%				|	0.028	|	0.51	|	280			|
|	3			|	C-43115		|	1.4%				|	0.026	|	0.50	|	260			|
|	4			|	C-77351		|	1.3%				|	0.023	|	0.52	|	240			|
|	5			|	C-19887		|	1.2%				|	0.024	|	0.53	|	220			|
|	6			|	C-69012		|	1.1%				|	0.022	|	0.44	|	210			|
|	7			|	C-33017		|	1.0%				|	0.021	|	0.49	|	200			|
|	8			|	C-87110		|	0.95%				|	0.019	|	0.47	|	195			|
|	9			|	C-15007		|	0.91%				|	0.018	|	0.46	|	190			|
|	10			|	C-34022		|	0.88%				|	0.017	|	0.43	|	188			|
=================================================================================================
 
---

## 6. Ograniczenia modelu
 - Model wykorzystuje syntetyczne dane rynkowe — brak prawdziwych danych giełdowych.
 - D zdefiniowany jako losowy udział aktywów — brak danych bilansowych.
 - Zmienność aktywów (σA) wyznaczana numerycznie — czuła na warunki brzegowe.
 - EDF nie jest bezpośrednio kalibrowany do danych klientów — wymaga mapowania kwantylowego.
 - Gaussian Copula nie odzwierciedla tail-dependence (brak architektury t-copula).
 - EDF strukturalny nie odzwierciedla cykliczności makro.
 - Brak stress-testów rynkowych (np. spadek cen akcji, zacieśnienie spreadów).

---

## 7. Ryzyko Modelu (Model Risk Assessment)
=========================================================================
|	Obszar					|	Ocena									|
|	Ryzyko danych			|	Wysokie (syntetyczne dane rynkowe)		|
|	Ryzyko metodologiczne	|	Średnie–wysokie (model strukturalny)	|
|	Ryzyko parametryzacji	|	Średnie									|
|	Ryzyko implementacji	|	Niskie									|
|	Ryzyko operacyjne		|	Niskie									|
|	Use risk				|	Średnie									|
=========================================================================	

Klasyfikacja: Medium–High Risk Model

---

## 8. Wersjonowanie i kontrola zmian
 - Model: KMV_v1.0
 - Solver: kmv_solver_v1.py
 - Mapowanie EDF: edf_mapping_v1.py
 - Symulacja portfelowa: kmv_copula_sim_v1.py
 - Język: Python 3.11
 - Biblioteki: numpy, pandas, scipy, matplotlib
 - Repo: GitHub 

---

## 9. Rekomendacja Walidacji
Status: APPROVED (analiza eksperymentalna / benchmarking)

Zalecenia:
 - wprowadzić stress-testy rynkowe (spadki cen akcji, wzrost σE),
 - dopracować dane bilansowe (rzeczywiste D zamiast losowego),
 - testy stabilności DD i EDF,
 - testy zgodności EDF z historycznym DR portfela,
 - rozważyć t-Copula,
 - przegląd modelu co 6 miesięcy.
 
 ---
## 10. Załączniki
 - Rozkład DD,
 - Rozkład EDF firm,
 - Mapa EDF -> klienci,
 - Tablice korelacji EDF vs PD,
 - Wyniki portfelowe (EL/UL/VaR/ES),
 - Ranking ryzyka klientów,
 - Kod solvera (V, σA),
 - Diagram przepływu KMV.
