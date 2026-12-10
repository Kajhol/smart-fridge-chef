# Wyniki rozpoznawania: wszystkie skany

Wygenerowane 10.12.2026 przez `uv run eval-scans`. Metryki (D-003) są przeliczone na aktualnych ręcznych listach (`ground_truth.json`) i zapisanych odpowiedziach modeli (`pred_*.json`), bez nowych wywołań modelu. Pliku nie poprawiamy ręcznie, tylko generujemy od nowa.

## Zbiór testowy

Skanów: 1, zdjęć: 4. Produktów ze słownika na ręcznych listach: 18 (12 widoczne, 6 częściowo, 0 schowane). Spoza słownika: 6, tych metryki nie liczą.

| Skan | Data | Zdjęcia | Ze słownika | widoczne | częściowo | schowane | Spoza słownika | Przebiegi |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| scan_001 | 12.11.2026 | 4 | 18 | 12 | 6 | 0 | 6 | 3 |

## Podsumowanie według modelu

Liczby zsumowane po wszystkich przebiegach danego modelu (recall = wszystkie znalezione / wszystkie oczekiwane), a nie średnia z procentów, więc większy skan waży więcej. Czas to mediana jednego skanu.

| Model | Skany | Przebiegi | Recall | Recall: widoczne | Recall: częściowo | Recall: schowane | Precision | F1 | Halucynacje | Duplikaty | Czas |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| `gemini-3.1-flash-lite` | 1 | 2 | 58% (21/36) | 79% (19/24) | 17% (2/12) | – | 88% | 0,70 | 3 | 0 | 3,6 s |
| `gemini-3.6-flash` | 1 | 1 | 72% (13/18) | 92% (11/12) | 33% (2/6) | – | 81% | 0,76 | 2 | 1 | 46,6 s |

## Wszystkie przebiegi

| Skan | Model | Recall | Recall: widoczne | Recall: częściowo | Precision | F1 | Halucynacje | Duplikaty | Czas |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| scan_001 | `gemini-3.1-flash-lite` | 61% (11/18) | 83% (10/12) | 17% (1/6) | 92% | 0,73 | 1 | 0 | – |
| scan_001 | `gemini-3.1-flash-lite` | 56% (10/18) | 75% (9/12) | 17% (1/6) | 83% | 0,67 | 2 | 0 | 3,6 s |
| scan_001 | `gemini-3.6-flash` | 72% (13/18) | 92% (11/12) | 33% (2/6) | 81% | 0,76 | 2 | 1 | 46,6 s |

## Najczęstsze błędy

W nawiasie: w ilu przebiegach (gdy więcej niż w jednym).

**`gemini-3.1-flash-lite`**

- Pominięte: masło (2), szczypiorek (2), kukurydza (2), czosnek (2), cytryna (2), majonez (2), musztarda, ogórek
- Halucynacje: cebula, czarne oliwki, pomidory z puszki
- Duplikaty: –

**`gemini-3.6-flash`**

- Pominięte: masło, szczypiorek, kukurydza, czosnek, cytryna
- Halucynacje: pierś z kurczaka, oliwa z oliwek
- Duplikaty: musztarda
