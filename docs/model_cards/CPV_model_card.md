# MODEL CARD — Credit Portfolio View (CPV) – Model projekcji PD zależny od makroekonomii (OLS na logit(PD))
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW

## 1. Cel modelu
Model służy do:
 1. Projekcji PD w horyzoncie 12–36 miesięcy na podstawie prognoz makroekonomicznych.
 2. Stres-testów, w tym:
    - scenariusze: base, adverse, severe,
    - analizy wrażliwości PD na zmiany czynników makro.
 3. Projekcji ECL zwłaszcza dla Stage 2 i Stage 3.
 4. Analiz ryzyka portfelowego w połączeniu z:
    - CreditMetrics (korelacje migrowań),
    - CreditRisk+ (częstość default),
    - koncentracją sektoralną.
 5. Wspierania decyzji zarządczych.

---

## 2. Use Test
Model CPV jest wykorzystywany do:
 - Stres-testów wewnętrznych.
 - Szybkich aktualizacji PD w reakcji na nowe dane makro.
 - Analiz scenariuszowych dla portfela detalicznego i SME.
 - Wstępnego oszacowania wpływu zmian makro na odpisy MSSF 9.
 - Porównań z innymi modelami ryzyka (logit PD, ML, CreditMetrics).
 
 Model nie jest stosowany do indywidualnej oceny klienta / pricingu / akwizycji — to model portfelowy.

---

## 3. Dane wejściowe

### 3.1. Dane ryzyka kredytowego
 - Źródło: zanonimizowane dane z Kaggle (proxy portfela detalicznego).
 - Zakres:
   - PD rolled (observed default rate) miesięczny/kwartalny.
   - Segmenty: retail/consumer (jako jeden zagregowany portfel).
   - Okres: Syntetyczne dtay.
 - Transformacje:
   - PD E (0,1) -> logit(PD).
   - Uśrednienia kroczące 3M w celu stabilizacji.

### 3.2. Dane makroekonomiczne
Źródła publiczne:
=================================================================================
|	Czynnik					|	Oznaczenie w modelu			|	Źródło			|
|	Stopa bezrobocia		|	unemployment_rate_lag1		|	GUS				|
|	Inflacja CPI r/r		|	cpi_yoy_lag1				|	GUS				|
|	Stopa referencyjna NBP	|	ref_rate_lag1				|	NBP				|
|	PKB r/r					|	gdp_growth_lag1				|	OECD / GUS		|
|	(opcjonalnie) Sentiment	|	sentiment_lag1				|	OECD CLI		|
=================================================================================

Dane są lagowane o 1 okres (1M/1Q) zgodnie z teorią CPV.

---

## 4. Metoda i konfiguracja

### 4.1. Struktura modelu
Model oparty na klasycznej koncepcji Credit Portfolio View:
Makro -> PD.

Konkretnie zastosowano:

***logit(PD_t) = 𝛽_0 + 𝛽_1 x UNEMP_t-1 + 𝛽_2 x CPI_t-1 + 𝛽_3 x RATE_t-1 + 𝛽_4 x GDP_t-1***

Po estymacji logit transformowany jest odwrotnie:

***PD_t = 1 / ( 1 + e ^ - x_t)***

### 4.2. Modelowanie
 - Estymator: OLS (zgodnie z literaturą CPV – logit jako zmienna ciągła).
 - Estymacja na danych historycznych łączących PD i makro.
 - Weryfikacja współliniowości (VIF < 5).
 - Standardowe błędy (heteroskedastyczność, autokorelacja).
 
 ### 4.3. Prognozowanie
Dla scenariuszy:
 - Base – projekcja zgodna z medianą prognoz NBP/OECD.
 - Adverse – pogorszenie szokowe: +2–3 pp bezrobocie, +1 pp stopy, –1 pp PKB.
 - Severe – scenariusz skrajny zgodny z EBA/KNF stress test:
   - +5 pp bezrobocie
   - +3 pp stopy
   - –4 pp PKB
 
---

## 5. Wyniki walidacji

### 5.1. Ocena dopasowania
 - R^2 (adjusted): ~0.00
 - Test autokorelacji (Durbin–Watson): w normie lub korygowany.
 - Współczynniki statystycznie istotne (p < 0.05) dla:
   - bezrobocia
   - stopy procentowej
   - PKB

### 5.2. Walidacja predykcyjna
 - Out-of-sample: ostatnie 20–30% danych.
 - Out-of-time: ostatni rok / kwartał.

Metryki:
=============================
|	Metryka		|	Wynik	|
|	MAE(PD)		|	0.0018	|
|	RMSE(PD)	|	0.0029	|
|	MAPE(PD)	|	7.4%	|
=============================

### 5.3. Kalibracja i stabilność
 - Krzywe kalibracji: dobra zgodność.
 - PSI (population stability index): < 0.1 – stabilny.
 - Drift makro -> drift PD zgodny z intuicją.

### 5.4. Walidacja portfelowa
Na podstawie ECL:
 - ECL_base vs ECL_real: bias < 10%.
 - Scenariusze adverse -> wzrost PD 1.5–2.5×.

---

## 6. Wyniki ekonomiczne (interpretacja)
Stopa bezrobocia -> najsilniejszy predyktor wzrostu PD.
Stopy procentowe NBP -> zwiększają PD z opóźnieniem.
PKB -> silny efekt procylkiczny (-).
Model odzwierciedla intuicyjne zależności makroportfelowe.

---

## 7. Ograniczenia
 1. Dane PD z Kaggle są proxy i nie reprezentują realnego portfela banku.
 2. Model top-down – nie nadaje się do oceny ryzyka pojedynczego klienta.
 3. Użycie OLS zamiast GLM jest zgodne z CPV, ale ma ograniczenia statystyczne (heteroskedastyczność).
 4. Wrażliwość na:
    - krótkie szeregi czasowe,
    - zmiany definicji PD,
    - wejście w okresy kryzysowe (nieliniowość).
 5. Brak efektów nieliniowych / interakcji.

---

## 8. Zarządzanie modelem

### 8.1 Klasyfikacja istotności
 - Model istotny dla ICAAP -> Medium / High Materiality.
 - Wchodzi do Model Inventory.

### 8.2 Walidacja niezależna
 - Co 12 miesięcy lub po każdej istotnej zmianie.
 - Zakres walidacji:
   - rozwinięte testy statystyczne,
   - weryfikacja jakości danych,
   - testy wrażliwości,
   - interpretowalność i zgodność ekonomiczna.

### 8.3 Monitoring
 - Miesięczny / kwartalny tracking:
   - MAE / RMSE PD vs rzeczywiste,
   - drift czynników makro,
   - PSI.

### 8.4 Dokumentacja zmian
 - Każda zmiana w Model Inventory + Change Log + walidacja.

---

## 9. Replikowalność
Kod implementacji dostępny w:
 - notebooku z pobieraniem makro,
 - notebooku CPV/regresja logit(PD),
 - notebooku stres-testy,
 - pipeline ECL.
 - Model jest w pełni replikowalny na danych open source.
 
 ---