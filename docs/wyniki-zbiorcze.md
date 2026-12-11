# Wyniki rozpoznawania: wszystkie skany

Wygenerowane 11.12.2026 przez `uv run eval-scans`. Metryki (D-003) są przeliczone na aktualnych ręcznych listach (`ground_truth.json`) i zapisanych odpowiedziach modeli (`pred_*.json`), bez nowych wywołań modelu. Pliku nie poprawiamy ręcznie, tylko generujemy od nowa.

## Zbiór testowy

Skanów: 2, zdjęć: 8. Produktów ze słownika na ręcznych listach: 34 (22 widoczne, 12 częściowo, 0 schowane). Spoza słownika: 14, tych metryki nie liczą.

| Skan | Data | Zdjęcia | Ze słownika | widoczne | częściowo | schowane | Spoza słownika | Przebiegi |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| scan_001 | 12.11.2026 | 4 | 18 | 12 | 6 | 0 | 6 | 3 |
| scan_002 | 10.12.2026 | 4 | 16 | 10 | 6 | 0 | 8 | 3 |

## Uwagi do skanów

- **scan_002**: Lodówka znajomej osoby. Lista spisana ze zdjęć, a nie przy otwartej lodówce: brak produktów schowanych, ilości szacunkowe (błędu ilości nie interpretujemy). Zdjęcie całej lodówki (shelves_lower) pokazuje też górne półki i szufladę, więc te produkty są na dwóch zdjęciach (test duplikatów). Nie zidentyfikowaliśmy: słoika z wodą na drzwiach, białej butelki na trzeciej półce, pojemników na górnej półce i zielonej torebki na dolnej półce.
  - Nie liczymy `honey` (miód): słoik na dole drzwi: model widzi miód, my nie umiemy rozstrzygnąć (prawdopodobnie woda), więc nie liczymy

## Podsumowanie według modelu

Liczby zsumowane po wszystkich przebiegach danego modelu (recall = wszystkie znalezione / wszystkie oczekiwane), a nie średnia z procentów, więc większy skan waży więcej. Czas to mediana jednego skanu.

| Model | Skany | Przebiegi | Recall | Recall: widoczne | Recall: częściowo | Recall: schowane | Precision | F1 | Halucynacje | Duplikaty | Czas |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| `gemini-3.1-flash-lite` | 2 | 4 | 60% (41/68) | 75% (33/44) | 33% (8/24) | – | 89% | 0,72 | 5 | 0 | 6,5 s |
| `gemini-3.6-flash` | 2 | 2 | 71% (24/34) | 86% (19/22) | 42% (5/12) | – | 89% | 0,79 | 2 | 1 | 35,5 s |

## Wszystkie przebiegi

| Skan | Model | Recall | Recall: widoczne | Recall: częściowo | Precision | F1 | Halucynacje | Duplikaty | Czas |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| scan_001 | `gemini-3.1-flash-lite` | 61% (11/18) | 83% (10/12) | 17% (1/6) | 92% | 0,73 | 1 | 0 | – |
| scan_001 | `gemini-3.1-flash-lite` | 56% (10/18) | 75% (9/12) | 17% (1/6) | 83% | 0,67 | 2 | 0 | 3,6 s |
| scan_001 | `gemini-3.6-flash` | 72% (13/18) | 92% (11/12) | 33% (2/6) | 81% | 0,76 | 2 | 1 | 46,6 s |
| scan_002 | `gemini-3.1-flash-lite` | 56% (9/16) | 60% (6/10) | 50% (3/6) | 90% | 0,69 | 1 | 0 | 8,9 s |
| scan_002 | `gemini-3.1-flash-lite` | 69% (11/16) | 80% (8/10) | 50% (3/6) | 92% | 0,79 | 1 | 0 | 6,5 s |
| scan_002 | `gemini-3.6-flash` | 69% (11/16) | 80% (8/10) | 50% (3/6) | 100% | 0,81 | 0 | 0 | 24,4 s |

## Najczęstsze błędy

W nawiasie: w ilu przebiegach (gdy więcej niż w jednym).

**`gemini-3.1-flash-lite`**

- Pominięte: majonez (4), czosnek (3), masło (2), szczypiorek (2), kukurydza (2), cytryna (2), szynka (2), mleko (2)
- Halucynacje: cebula (2), czarne oliwki, pomidory z puszki, musztarda
- Duplikaty: –

**`gemini-3.6-flash`**

- Pominięte: mleko (2), masło, szczypiorek, kukurydza, czosnek, cytryna, szynka, majonez
- Halucynacje: pierś z kurczaka, oliwa z oliwek
- Duplikaty: musztarda
