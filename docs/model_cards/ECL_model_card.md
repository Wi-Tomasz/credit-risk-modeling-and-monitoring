# MODEL CARD — ECL_12M (Expected Credit Loss 12-months)
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW

## 1. Cel modelu
Model ECL_12M wylicza 12-miesięczną oczekiwaną stratę kredytową zgodnie z MSSF 9 i wytycznymi KNF.
Model wykorzystuje składowe:
 - PD_12m_cal – skalibrowane 12-miesięczne prawdopodobieństwo defaultu
 - LGD – strata w przypadku defaultu
 - EAD – ekspozycja na moment defaultu
i wylicza:
 ***ECL_12M = PD_12m x LGD x EAD***

Model jest wykorzystywany do:
 - obliczania rezerw MSSF 9 dla Stage 1 (12m)
 - backtestingu jakości PD/LGD/EAD
 - analizy ryzyka kredytowego na poziomie klienta i portfela
 - stress-testów

---

## 2. Use Test
Model jest aktywnie wykorzystywany w procesach operacyjnych:

### 2.1. Obszary wykorzystania
=================================================================================
|	Proces						|	Wykorzystanie modelu						|
|	MSSF 9						|	wyliczanie ECL Stage 1						|
|	Kontrola ryzyka				|	analiza kosztu ryzyka, alokacja kapitału	|
|	ICAAP						|	stress-testy ECL							|
|	Raportowanie zarządcze		|	analiza strat, segmentacja, monitoring		|
=================================================================================

### 2.2. Wpływ na decyzje
 - ECL wpływa bezpośrednio na wynik finansowy i poziom rezerw.
 - ECL jest raportowane kwartalnie do regulatorów.
 - ECL jest elementem capital planning.

### 2.3. Override Policy
(ECL nie podlega manualnym override — korygowalne są jedynie inputy: PD/LGD/EAD lub expert overlays na poziomie agregacji.)

---

## 3. Dane wejściowe

### 3.1. Zakres danych

Wszystkie obliczenia bazują na rozszerzonym portfelu:
 - application_train (307 511 obs.)
 - join z:
   - bureau
   - previous_application
   - installments_payments
   - credit_card_balance
   - pos_cash_balance
Po agregacjach i imputacji:
finalny dataset = 307 511 obserwacji × 47 zmiennych.

### 3.2. Główne zmienne wejściowe
Kluczowe inputy do formuły ECL:
 - PD_12m_cal – wynik z modelu PD
 - LGD – stała lub profilowana (tu: głównie 0.60 - 0.75)
 - EAD – wartość ekspozycji

Zbiory agregowane:
 - Bureau: liczba kredytów, aktywne/zamkniętę, max DPD
 - Previous application: liczba wniosków, zaakceptowane/odzucone
 - Instalments: średnie i maksymalne opóźnienia
 - CC balance: saldo, DPD
 - POS cash: months balance, dpd

### 3.3. Missing values
Wszystkie brakujące wartości zamieniono na:
 - flag_missing = 1
 - imputacja medianą (numeric_only=True)

### 3.4. Anomalie danych
 - niespójne DAYS_EMPLOYED w inputach nie wpływają na ECL (nie są używane)
 - LGD/EAD bez braków; PD po kalibracji

---

## 4. Metodyka obliczeń

### 4.1. ECL na poziomie kontraktu
 ***ECL_i = PD_i x LGD_i x EAD_i***
 
Zaimplementowane jako:

portfolio["ECL_12m_contract"] = portfolio["PD_12m_cal"] * portfolio["LGD"] * portfolio["EAD"]

### 4.2. ECL na poziomie klienta
Sumowanie kontraktów:

ECL_client = ∑​_ke_kontrakty ECL_k

### 4.3. ECL dla całego portfela

ECL_total = ∑​_i ECL_i

### 4.4. Agregacje dodatkowe
 - PD_mean, PD_max
 - EAD_total
 - LGD_mean
 
---

## 5. Wyniki obliczeń ECL

### 5.1. Wyniki na poziomie kontraktu
Przykład:
=====================================================================
|	SK_ID	|	PD			|	LGD		|	EAD			|	ECL		|
|	100002	|	0.499998	|	0.60	|	406 597		|	121 978	|
|	100003	|	0.033842	|	0.60	|	1 293 502	|	26 265	|
|	100004	|	0.046400	|	0.75	|	135 000		|	4 698	|
=====================================================================

### 5.2. Łączna 12-miesięczna strata ECL

ECL_total = 8 337 429 918.45

(identycznie kontrakt vs klient — brak duplikatów SK_ID_CURR)

### 5.3. Rozkład ECL (na klienta)
Percentyle:
=================================
|	Percentyl	|	ECL			|
|	25%			|	7 090		|
|	50%			|	16 539		|
|	75%			|	35 014		|
|	90%			|	63 958		|
|	95%			|	87 625		|
|	99%			|	154 314		|
=================================
Charakterystyka: silnie prawostronny rozkład strat — zgodny z naturą portfeli retail.

---

## 6. Walidacja modelu ECL
ECL zależy od jakości PD -> dlatego wykonano:
 - backtesting ECL vs realized loss
 - testy Kupca / Christoffersen dla trafności PD
 - test ECL bias
 - walidacja kwartalna per application cohort
 
### 6.1. Backtest ECL vs Realized Loss (kwartalnie)
Przykład:
=====================================================================================
|	Kwartał		|	ECL_sum		|	Realized Loss	|	Bias		|	Bias ratio	|
|	2008Q1		|	207.9M		|	196.5M			|	+11.3M		|	1.058		|
|	2008Q2		|	208.1M		|	215.4M			|	–7.3M		|	0.966		|
=====================================================================================

Backtesting 40 kwartałów pokazuje:
 - bias ratio ≈ 0.996
 - brak systematycznego przeszacowania / niedoszacowania
 - stabilne dopasowanie

### 6.2. Testy PD wspierające ECL
Kupiec UC Test: p-value = 0.436 -> brak błędu poziomu PD
Christoffersen CC Test: p-value < 0.001 -> klastrowanie defaultów
Binomial Test: p-value = 0.783 -> PD poprawnie skalibrowane

### 6.3. Bias skumulowany ECL

ECL_bias_cumulative = − 32.36 mln

ECL minimalnie niedoszacowuje straty (~0.4%).
Mieści się to w akceptowalnych normach MSSF 9.
---

## 7. Stabilność i drift danych
ECL nie wykazuje driftu — potwierdzone przez:
 - stabilność PD (PSI = 0.00086)
 - stabilne LGD i EAD
 - brak zmian w strukturze portfela

---

## 8. Interpretowalność
ECL dziedziczy interpretowalność z PD oraz struktury LGD/EAD.
SHAP potwierdza:
 - EXT_SOURCE_1/2/3
 - AMT_CREDIT
 - AMT_GOODS_PRICE
 - zapytania kredytowe
jako głównych driverów PD -> wprost wpływają na ECL. 

---

## 9. Ograniczenia modelu
 - ECL zależy od jakości inputów (PD model, LGD assumptions).
 - PD jest point-in-time, bez komponentu makro.
 - LGD uproszczone (stałe) -> brak segmentacji wg produktu.
 - Dane Kaggle — nie odzwierciedlają w pełni bankowego portfela.
 - Brak korekt eksperckich (overlay).
 
 ---
 
## 10. Ryzyko modelu (Model Risk)
=========================================================================
|	Obszar			|	Ocena											|
|	Dane			|	średnie											|
|	Metodologia		|	niskie–średnie									|
|	Implementacja	|	niskie											|
|	Operacyjne		|	niskie											|
|	Use risk		|	średnie (zależność od PD + uproszczone LGD/EAD)	|
=========================================================================

Całkowita ocena: Medium Risk Model

---

## 11. Wersjonowanie i kontrola zmian
 - Model: ECL_12M_v1.0
 - Pipeline wejściowy: portfolio_agg.joblib
 - PD model: PD_12M_v1.0 + iso_regression.pkl
 - Język i biblioteki: Python 3.11, pandas, numpy, matplotlib
 - Repo: GitHub

---

## 12. Rekomendacja Walidacji
Model: APPROVED
Zalecenia:
 - półroczny backtesting ECL
 - włączenie komponentu makroekonomicznego
 - segmentacja LGD (produkt / LTV)
 - monitorowanie driftu PD i EAD
 
 ---
 
 ## 13. Załączniki
 - histogram ECL klienta
 - tabela percentyli
 - backtesting ECL vs realized
 - testy Kupiec & Christoffersen
 - wykres bias_cumsum
 - pipeline kodowy obliczeń