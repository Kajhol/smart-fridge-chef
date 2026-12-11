# Wyniki rozpoznawania: wszystkie skany

Wygenerowane 11.12.2026 przez `uv run eval-scans`. Metryki (D-003) są przeliczone na aktualnych ręcznych listach (`ground_truth.json`) i zapisanych odpowiedziach modeli (`pred_*.json`), bez nowych wywołań modelu. Pliku nie poprawiamy ręcznie, tylko generujemy od nowa.

## Zbiór testowy

Skanów: 3, zdjęć: 11. Produktów ze słownika na ręcznych listach: 54 (28 widoczne, 24 częściowo, 2 schowane). Spoza słownika: 24, tych metryki nie liczą.

| Skan | Data | Zdjęcia | Ze słownika | widoczne | częściowo | schowane | Spoza słownika | Przebiegi |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| scan_001 | 12.11.2026 | 4 | 18 | 12 | 6 | 0 | 6 | 3 |
| scan_002 | 10.12.2026 | 4 | 16 | 10 | 6 | 0 | 8 | 3 |
| scan_003 | 11.12.2026 | 3 | 20 | 6 | 12 | 2 | 10 | 3 |

## Uwagi do skanów

- **scan_002**: Lodówka znajomej osoby. Lista spisana ze zdjęć, a nie przy otwartej lodówce: brak produktów schowanych, ilości szacunkowe (błędu ilości nie interpretujemy). Zdjęcie całej lodówki (shelves_lower) pokazuje też górne półki i szufladę, więc te produkty są na dwóch zdjęciach (test duplikatów). Nie zidentyfikowaliśmy: słoika z wodą na drzwiach, białej butelki na trzeciej półce, pojemników na górnej półce i zielonej torebki na dolnej półce.
  - Nie liczymy `honey` (miód): słoik na dole drzwi: model widzi miód, my nie umiemy rozstrzygnąć (prawdopodobnie woda), więc nie liczymy
- **scan_003**: Lodówka koleżanki. Listę spisała właścicielka przy lodówce (ilości z jej opisu, część szacowana: „końcówka”, „pół”), widoczność oznaczyliśmy my na podstawie zdjęć. Zdjęcia przesłane komunikatorem, zmniejszone do 1152×2048. Niepewne: puszka „Bio light … kokos 400 ml” na górnej półce (na liście jako woda kokosowa, etykieta sugeruje mleczko kokosowe) i torebka w szufladzie na dole zdjęcia półek dolnych (nie wiemy, co w niej jest).
  - Nie liczymy `coconut_milk` (mleko kokosowe): puszka „Bio light … kokos 400 ml”: według właścicielki woda kokosowa, według etykiety (i modelu) mleczko kokosowe; nie rozstrzygnęliśmy, więc nie liczymy

## Podsumowanie według modelu

Liczby zsumowane po wszystkich przebiegach danego modelu (recall = wszystkie znalezione / wszystkie oczekiwane), a nie średnia z procentów, więc większy skan waży więcej. Czas to mediana jednego skanu.

| Model | Skany | Przebiegi | Recall | Recall: widoczne | Recall: częściowo | Recall: schowane | Precision | F1 | Halucynacje | Duplikaty | Czas |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| `gemini-3.1-flash-lite` | 3 | 6 | 53% (57/108) | 80% (45/56) | 25% (12/48) | 0% (0/4) | 84% | 0,65 | 11 | 0 | 8,9 s |
| `gemini-3.6-flash` | 3 | 3 | 59% (32/54) | 89% (25/28) | 29% (7/24) | 0% (0/2) | 89% | 0,71 | 3 | 1 | 24,4 s |

## Wszystkie przebiegi

| Skan | Model | Recall | Recall: widoczne | Recall: częściowo | Precision | F1 | Halucynacje | Duplikaty | Czas |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| scan_001 | `gemini-3.1-flash-lite` | 61% (11/18) | 83% (10/12) | 17% (1/6) | 92% | 0,73 | 1 | 0 | – |
| scan_001 | `gemini-3.1-flash-lite` | 56% (10/18) | 75% (9/12) | 17% (1/6) | 83% | 0,67 | 2 | 0 | 3,6 s |
| scan_001 | `gemini-3.6-flash` | 72% (13/18) | 92% (11/12) | 33% (2/6) | 81% | 0,76 | 2 | 1 | 46,6 s |
| scan_002 | `gemini-3.1-flash-lite` | 56% (9/16) | 60% (6/10) | 50% (3/6) | 90% | 0,69 | 1 | 0 | 8,9 s |
| scan_002 | `gemini-3.1-flash-lite` | 69% (11/16) | 80% (8/10) | 50% (3/6) | 92% | 0,79 | 1 | 0 | 6,5 s |
| scan_002 | `gemini-3.6-flash` | 69% (11/16) | 80% (8/10) | 50% (3/6) | 100% | 0,81 | 0 | 0 | 24,4 s |
| scan_003 | `gemini-3.1-flash-lite` | 35% (7/20) | 100% (6/6) | 8% (1/12) | 78% | 0,48 | 2 | 0 | 10,4 s |
| scan_003 | `gemini-3.1-flash-lite` | 45% (9/20) | 100% (6/6) | 25% (3/12) | 69% | 0,55 | 4 | 0 | 13,1 s |
| scan_003 | `gemini-3.6-flash` | 40% (8/20) | 100% (6/6) | 17% (2/12) | 89% | 0,55 | 1 | 0 | 18,1 s |

## Najczęstsze błędy

W nawiasie: w ilu przebiegach (gdy więcej niż w jednym).

**`gemini-3.1-flash-lite`**

- Pominięte: syrop klonowy (6), musztarda (5), majonez (4), ketchup (4), czosnek (3), masło (2), szczypiorek (2), kukurydza (2)
- Halucynacje: czarne oliwki (3), ser żółty (3), cebula (2), pomidory z puszki, musztarda, szynka
- Duplikaty: –

**`gemini-3.6-flash`**

- Pominięte: syrop klonowy (3), mleko (2), ketchup (2), musztarda (2), masło, szczypiorek, kukurydza, czosnek
- Halucynacje: pierś z kurczaka, oliwa z oliwek, kapusta
- Duplikaty: musztarda
