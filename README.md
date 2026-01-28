# Portfel modelowania ryzyka kredytowego

Kompleksowy projekt modelowania ryzyka kredytowego portfela obejmujący:
- modelowanie PD (Logit, LightGBM)
- ECL MSSF 9 (12m)
- ramy ryzyka portfela:
- CreditMetrics
- CreditRisk+
- CreditPortfolioView (CPV)
- KMV / EDF (PoC)
- walidację, monitorowanie i zarządzanie modelami (KNF)

## Kontekst regulacyjny
- W & R rekomendacji KNF
- MSSF 9
- Zarządzanie ryzykiem modeli (benchmark SR 11-7)

## Struktura projektu
- dane/ – dane surowe, przetworzone i makroekonomiczne
- modele/ – modele serializowane
- notatniki/ – modelowanie, walidacja, monitorowanie
- monitorowanie/ – progi i podsumowanie monitorowania
- dokumenty/ – karty modeli, raporty walidacyjne i końcowe
- pulpit nawigacyjny/ – pulpit nawigacyjny Plotly Dash

## Jak uruchomić
1. Utwórz środowisko:
***conda env create -f environment.yml***
***conda activate credit-risk***
2. Uruchom notatniki w kolejności (00 -> 08)
3. Wyniki zapisane w `data/processed`
4. Podsumowanie monitorowania dostępne w `monitoring/monitoring_summary.md`

## Panel
Panel Plotly Dash z wykorzystaniem przetworzonych wyników.
*** python generate_alerts.py***
***python app.py***

## Zastrzeżenie
Projekt ma charakter edukacyjny / PoC, wykorzystuje publiczne dane Kaggle.
Nie jest produkcyjnym modelem IRB.
