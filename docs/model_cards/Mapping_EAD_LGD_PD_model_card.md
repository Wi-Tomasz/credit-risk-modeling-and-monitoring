# MODEL CARD — Mapowanie EAD / LGD / PD (Exposure at Default, Loss Given Default, Probability of Default)
Wersja: 1.0
Data: 30/11/2025
Właściciel modelu: TW
Właściciel biznesowy: TW
Typ: Reguły / Mapping / Parametryzacja
Użycie: MSSF 9, stress-testy, CreditRisk+

## 1. Cel mapowania

Celem mapowania jest skonstruowanie komponentów EAD, LGD i PD niezbędnych do:
 - wyliczenia 12m ECL dla portfela detalicznego
 - analizy strat portfelowych
 - modelowania rozkładu strat (CreditRisk+, Monte Carlo)
 - stress-testów makroekonomicznych
 - badania ryzyka koncentracji
 - raportowania wg Rekomendacji KNF

Mapowanie nie jest modelem w sensie statystycznym — to deterministyczny mapping regułowy oparty o:
 - dostępne dane z Home Credit (Kaggle),
 - uproszczone założenia zgodne z literaturą,
 - zgodność z KNF w zakresie governance i dokumentacji.

---

## 2. Use Test
Model jest aktywnie wykorzystywany w procesach operacyjnych:

### 2.1. Obszary wykorzystania
=================================================================================
|	Obszar					|	Wykorzystanie									|
|	MSSF 9					|	EAD, LGD, PD_12m -> ECL_12m						|
|	ICAAP					|	Straty w stresie, parametry CreditRisk+			|
|	Monitoring portfela		|	LGD/EAD sanity checks, segmentacja strat		|
|	Decyzje kredytowe		|	PD modelowe (osobno) + LGD/EAD operacyjne		|
|	Stress-testy			|	wykorzystanie mappingu w analizach wrażliwości	|
=================================================================================

### 2.2. Wpływ na decyzje
 - EAD wpływa bezpośrednio na wartość ECL.
 - LGD wpływa na parametry modeli rozkładu strat.
 - PD jest komponentem modelu PD_12m (osobna Model Card), ale tutaj stanowi wejście do ECL i stress-testów.

### 2.3. Governance
 - mapy są częścią Model Inventory -> klasa: „Model wspierający”.
 - zmiany podlegają procesowi Model Change Policy.
 - kwartalne sanity checks i backtesting ECL.

---

## 3. Dane wejściowe
Źródło danych:
application_train.csv (Home Credit Default Risk – Kaggle)

Liczba obserwacji: 307 511
Główne dane kontraktowe wykorzystywane przez mapping:
=================================================================
|	Parametr			|	Kolumny								|
|	PD					|	PD_12m_cal (z osobnego modelu PD)	|
|	EAD					|	AMT_CREDIT							|
|	LGD					|	NAME_CONTRACT_TYPE					|
=================================================================

---

## 4. Logika mapowania (metodologia)

### 4.1. EAD (Exposure at Default)
Przyjęto uproszczony mapping:

***EAD = AMT_CREDIT***

Uzasadnienie:
 - domyślnie brak danych o spłatach historycznych i CRT (Credit Conversion Factors),
 - brak harmonogramów -> zastosowanie exposure at origination jako przybliżenie,
 - zgodne z literaturą dla portfeli bez danych behawioralnych.

Ograniczenia:
 - brak konwersji dla produktów odnawialnych (CCF),
 - brak amortyzacji -> EAD jest przeszacowane.

### 4.2. LGD (Loss Given Default)
LGD mapowane wg typu produktu:
=========================================
|	NAME_CONTRACT_TYPE		|	LGD		|
|	Cash loans				|	0.60	|
|	Revolving loans			|	0.75	|
|	Mortgage				|	0.30	|
|	Inne / brak				|	0.45	|
=========================================

Uzasadnienie:
 - oparte na literaturze i benchmarkach
 - brak danych o zabezpieczeniach
 - mapping deterministyczny, bez skalowania dla makro

Ograniczenia:
 - brak collateral-level LGD,
 - brak regionów,
 - brak recovery curves.
 
### 4.3. PD (Probability of Default)
PD pochodzi z modelu PD_12M, posiadającego osobną Model Card.
W tym mappingu PD jest traktowane jako wejściowy komponent ECL, nie model.

### 4.4. Obliczanie ECL

***ECL_12m = PD_12M x LGD x EAD***
 
---

## 5. Walidacja (testy jakościowe i liczbowe)
Mapowanie LGD/EAD to nie model statystyczny -> podlega walidacji wg Rekomendacji W i R.

### 5.1. Walidacja jakościowa
 - definicje LGD zgodne z literaturą
 - ujemne wartości LGD/EAD wykluczone (assert > 0)
 - spójność z PD i ECL
 - mapping stabilny
 - brak nadmiernej złożoności

### 5.2. Walidacja ilościowa
Przeprowadzone testy:
=============================================================================================================
|	Test					|	Wynik																		|
|	EAD >=0					|	Spełnione																	|
|	LGD e [0;1]				|	Spełnione																	|
|	Histogram LGD			|	3 tryby zgodnie z typami produktów											|
|	Histogram EAD			|	silna skośność, zgodna ze strukturą portfela								|
|	ECL sanity checks		|	brak wartości ekstremalnych poza wyjątkiem uzasadnionym wysokim kredytem	|
=============================================================================================================

### 5.3. Backtesting
Brak danych historycznych -> backtesting ograniczony do:
 - porównania rozładów
 - analiza percentyli
 - metryki koncentracji starat

### 5.4. Porównanie PD modelowego vs PD z kontraktów
Zostało przeprowadzone: rozkłady, bias, histogramy, ratio.
Wyniki: zakresy zgodne, bias niewielki w dolnych decylach.

---

## 6. Wyniki – agregacja portfela
Łączny 12m ECL portfela
8 337 429 918.45 PLN

Percentyle:
=====================================
|	Percentyl		|	ECL			|
|	25%				|	7 090		|
|	50%				|	16 539		|
|	75%				|	35 014		|
|	90%				|	63 958		|
|	95%				|	87 625		|
|	99%				|	154 315		|
=====================================

Interpretacja:
 - portfel mocno zdywersyfikowany,
 - duże ogony wynikają z dużych ekspozycji.

---

## 7. Ograniczenia mapowania
Główne ograniczenia:
 - brak danych o zabezpieczeniach -> uproszczenie LGD
 - brak amortyzacji -> EAD ≈ wartość początkowa
 - dane Kaggle -> nie jest to portfel banku
 - brak segmentacji wg regionu, wieku, scoringu
 - LGD stałe, nie makro-wrażliwe

Wpływ na ryzyko modelu:
 - ryzyko przeszacowania EAD – średnie
 - ryzyko niedoszacowania LGD w stresie – wysokie
 - ryzyko danych – wysokie (syntetyczne dane)

---

## 8. Model Risk Assessment
=================================================================
|	Obszar						|	Ocena						|
|	Ryzyko danych				|	Wysokie						|
|	Ryzyko metodologiczne		|	Średnie (benchmark LGD)		|
|	Ryzyko operacyjne			|	Niskie						|
|	Ryzyko wdrożeniowe			|	Niskie						|
|	Ryzyko użycia (use test)	|	Średnie						|
|	Ryzyko nadmiernej prostoty	|	Wysokie (LGD constant)		|
=================================================================

Całkowita ocena: Medium–High Risk Parameter 

---

## 9. Wersjonowanie i kontrola zmian
 - Mapowanie: EAD_LGD_PD_mapping_v1.0
 - Środowisko: Python 3.11
 - Repozytorium: GitHub / model-risk
 
 ---
 
## 10. Rekomendacja Walidacji
Status: APPROVED – ograniczone
Zalecenia:
 - w kolejnej wersji wprowadzić:
   - CCF dla EAD (Revolving / Cards)
   - downturn LGD
   - segmentację LGD (wiek, produkt, zabezpieczenia)
   - walidację opartą o dane odzyskowe (jeśli dostępne)
 - stress-testy ekstremalne min. 3 razy w roku
 - pełna rewizja parametrów co 12 miesięcy
 
 ---
 
## 11. Załączniki
histogram LGD
histogram EAD
rozkład ECL
rozkład PD model vs kontrakty
sanity checks
kod mappingu
