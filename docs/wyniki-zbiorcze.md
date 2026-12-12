# Wyniki rozpoznawania: wszystkie skany

Wygenerowane 12.12.2026 przez `uv run eval-scans`. Metryki (D-003) są przeliczone na aktualnych ręcznych listach (`ground_truth.json`) i zapisanych odpowiedziach modeli (`pred_*.json`), bez nowych wywołań modelu. Pliku nie poprawiamy ręcznie, tylko generujemy od nowa.

## Zbiór testowy

Skanów: 7, zdjęć: 23. Produktów ze słownika na ręcznych listach: 141 (89 widoczne, 39 częściowo, 13 schowane). Spoza słownika: 110, tych metryki nie liczą.

| Skan | Data | Zdjęcia | Ze słownika | widoczne | częściowo | schowane | Spoza słownika | Przebiegi |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| scan_001 | 12.11.2026 | 4 | 18 | 12 | 6 | 0 | 6 | 3 |
| scan_002 | 10.12.2026 | 4 | 16 | 10 | 6 | 0 | 8 | 3 |
| scan_003 | 11.12.2026 | 3 | 20 | 6 | 12 | 2 | 10 | 3 |
| scan_004 | 12.12.2026 | 3 | 25 | 18 | 4 | 3 | 13 | 6 |
| scan_005 | 12.12.2026 | 3 | 6 | 4 | 2 | 0 | 15 | 6 |
| scan_006 | 12.12.2026 | 3 | 31 | 21 | 6 | 4 | 26 | 6 |
| scan_007 | 12.12.2026 | 3 | 25 | 18 | 3 | 4 | 32 | 6 |

## Uwagi do skanów

- **scan_002**: Lodówka znajomej osoby. Lista spisana ze zdjęć, a nie przy otwartej lodówce: brak produktów schowanych, ilości szacunkowe (błędu ilości nie interpretujemy). Zdjęcie całej lodówki (shelves_lower) pokazuje też górne półki i szufladę, więc te produkty są na dwóch zdjęciach (test duplikatów). Nie zidentyfikowaliśmy: słoika z wodą na drzwiach, białej butelki na trzeciej półce, pojemników na górnej półce i zielonej torebki na dolnej półce.
  - Nie liczymy `honey` (miód): słoik na dole drzwi: model widzi miód, my nie umiemy rozstrzygnąć (prawdopodobnie woda), więc nie liczymy
- **scan_003**: Lodówka koleżanki. Listę spisała właścicielka przy lodówce (ilości z jej opisu, część szacowana: „końcówka”, „pół”), widoczność oznaczyliśmy my na podstawie zdjęć. Zdjęcia przesłane komunikatorem, zmniejszone do 1152×2048. Niepewne: puszka „Bio light … kokos 400 ml” na górnej półce (na liście jako woda kokosowa, etykieta sugeruje mleczko kokosowe) i torebka w szufladzie na dole zdjęcia półek dolnych (nie wiemy, co w niej jest).
  - Nie liczymy `coconut_milk` (mleko kokosowe): puszka „Bio light … kokos 400 ml”: według właścicielki woda kokosowa, według etykiety (i modelu) mleczko kokosowe; nie rozstrzygnęliśmy, więc nie liczymy
- **scan_004**: Lodówka koleżanki (pierwsza z trzech). Listę spisała właścicielka przy lodówce razem z widocznością (W/C/S), bez ilości: ilości szacunkowe ze zdjęć (błędu ilości nie interpretujemy). Odstępstwo od D-001: jedno zdjęcie wszystkich półek (shelves_upper) zamiast dwóch; zdjęcie szuflad pokazuje też przód dolnej półki, a zdjęcie półek górę szuflady (test duplikatów). Dopisaliśmy ze zdjęć dwie pozycje, których nie ma na liście właścicielki: bułki w torebce i zielone oliwki w słoiku. Jalapeño na liście właścicielki było dwa razy (słoiczek i papryczka), według niej to jedna pozycja: słoik Casa del Sur, wpisany jako chili_pepper (marynowane jalapeño zastąpi w przepisie papryczkę chili). Nie zidentyfikowaliśmy: białej butelki na dolnej półce, okrągłego żółtozielonego obiektu w szufladzie na warzywa (może patison z listy), dużego słoika Urbanek 480 g na górnej półce (prawdopodobnie suszone pomidory), małego czerwonego słoika na górnej półce i słoika „Love Veg” na dolnej półce.
  - Nie liczymy `buttermilk` (maślanka): biała butelka na dolnej półce: gemini-3.6-flash czyta „maślanka naturalna 1 l”, właścicielka nie wie, co to jest, więc nie liczymy
  - Nie liczymy `apple` (jabłko): okrągły żółtozielony obiekt w szufladzie na warzywa: modele widzą jabłko albo cytrynę, nie wiemy, co to jest (może patison), więc nie liczymy
  - Nie liczymy `lemon` (cytryna): ten sam okrągły żółtozielony obiekt w szufladzie na warzywa (patrz apple)
- **scan_005**: Lodówka koleżanki (druga z trzech). Listę spisała właścicielka przy lodówce razem z widocznością (W/C/S), bez ilości: ilości szacunkowe ze zdjęć (błędu ilości nie interpretujemy). Zdjęcia w niskiej rozdzielczości (585×439, przesłane komunikatorem), więc etykiety są słabo czytelne. Wody niegazowanej z listy nie spisujemy (D-003). Masło klarowane (żółty kubek na górnej półce) wpisane jako butter (zastąpi masło w przepisie). Butelka w drzwiach to według listy właścicielki oliwa, ale etykieta (odczytana przez gemini-3.6-flash, potwierdzona przez nas) mówi „olej z czarnuszki”, więc null: to nie olej do smażenia. Sosy gotowe (czosnkowy, miodowo-musztardowy, 1000 wysp, musztardowy, algierski) jako null.
- **scan_006**: Lodówka koleżanki (trzecia z trzech), bardzo pełna. Listę spisała właścicielka przy lodówce razem z widocznością (W/C/S), bez ilości: ilości szacunkowe ze zdjęć (błędu ilości nie interpretujemy). Zdjęcie dolnej półki obejmuje też szuflady, a zdjęcie półek pokazuje dolną półkę od przodu (test duplikatów: masło klarowane jest na obu). Nie spisujemy leków i pustych słoików z drzwi (to nie produkty). Napoje roślinne (owsiany, migdałowy) jako milk, jak w scan_002. Sok z cytryny jako lemon (alias lemon juice), kurczak wędzony jako chicken (alias cooked chicken), żółtko jako egg. Pietruszka to prawdopodobnie korzeń (w słowniku jest tylko natka), więc null. Oliwki w słoiku w drzwiach są ciemne, więc black_olives. Batat w prawym dolnym rogu dolnej szuflady dopisaliśmy ze zdjęcia (wskazał go gemini-3.6-flash, na liście właścicielki go nie było, ale według nas to batat). Nie zidentyfikowaliśmy: zielonych łodyg w środkowej szufladzie (dymka albo por) i zawartości plastikowych pojemników bez etykiet.
  - Nie liczymy `green_onion` (dymka / szczypior): zielone łodygi w środkowej szufladzie: nie ma ich na liście właścicielki, nie wiemy, czy to dymka, czy por, więc nie liczymy
- **scan_007**: Kolejna lodówka od koleżanki (ostatnia partia). Listę spisała właścicielka przy lodówce razem z widocznością (W/C/S), bez ilości: ilości szacunkowe ze zdjęć (błędu ilości nie interpretujemy). Zdjęcia to zrzuty ekranu telefonu (pasek godziny i czarne pasy u góry i u dołu). Zdjęcia półek górnych i dolnych częściowo się pokrywają (tiramisu, keczup, wędliny i sery są na obu, test duplikatów). Nie spisujemy rzeczy, które nie są jedzeniem: leków, probiotyku Lacidofil, karmy dla rybek (3 butelki) i 5 butelek suplementów Duolife w dolnej półce drzwi (wyglądają jak butelki wina). Z „4 sosów sojowych” właścicielki jeden to według etykiety Lea & Perrins, więc worcestershire_sauce. Seler to prawdopodobnie korzeń (w słowniku jest tylko naciowy), więc null. „Śmietanka” to prawdopodobnie pomarańczowy kubek Milsani na górnej półce, wpisany jako sour_cream (niepewne). Nie spisane przez właścicielkę: butelka limoncello na dolnej półce (alkohol spoza słownika).

## Podsumowanie według modelu

Liczby zsumowane po wszystkich przebiegach danego modelu (recall = wszystkie znalezione / wszystkie oczekiwane), a nie średnia z procentów, więc większy skan waży więcej. Czas to mediana jednego skanu.

| Model | Skany | Przebiegi | Recall | Recall: widoczne | Recall: częściowo | Recall: schowane | Precision | F1 | Halucynacje | Duplikaty | Czas |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| `claude-haiku-5-5` | 4 | 8 | 37% (65/174) | 51% (62/122) | 10% (3/30) | 0% (0/22) | 75% | 0,50 | 20 | 2 | 14,6 s |
| `claude-sonnet-5-5` | 4 | 4 | 41% (36/87) | 56% (34/61) | 13% (2/15) | 0% (0/11) | 82% | 0,55 | 7 | 1 | 8,6 s |
| `gemini-3.1-flash-lite` | 7 | 14 | 45% (127/282) | 63% (112/178) | 19% (15/78) | 0% (0/26) | 83% | 0,58 | 22 | 4 | 6,9 s |
| `gemini-3.6-flash` | 7 | 7 | 55% (77/141) | 75% (67/89) | 26% (10/39) | 0% (0/13) | 88% | 0,67 | 10 | 1 | 27,0 s |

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
| scan_004 | `claude-haiku-5-5` | 48% (12/25) | 61% (11/18) | 25% (1/4) | 86% | 0,62 | 2 | 0 | 16,5 s |
| scan_004 | `claude-haiku-5-5` | 44% (11/25) | 61% (11/18) | 0% (0/4) | 79% | 0,56 | 3 | 0 | 15,4 s |
| scan_004 | `claude-sonnet-5-5` | 56% (14/25) | 72% (13/18) | 25% (1/4) | 100% | 0,72 | 0 | 0 | 12,6 s |
| scan_004 | `gemini-3.1-flash-lite` | 52% (13/25) | 67% (12/18) | 25% (1/4) | 81% | 0,63 | 2 | 1 | 10,7 s |
| scan_004 | `gemini-3.1-flash-lite` | 48% (12/25) | 61% (11/18) | 25% (1/4) | 92% | 0,63 | 1 | 0 | 4,4 s |
| scan_004 | `gemini-3.6-flash` | 56% (14/25) | 78% (14/18) | 0% (0/4) | 93% | 0,70 | 1 | 0 | 23,4 s |
| scan_005 | `claude-haiku-5-5` | 83% (5/6) | 100% (4/4) | 50% (1/2) | 50% | 0,62 | 4 | 1 | 15,7 s |
| scan_005 | `claude-haiku-5-5` | 83% (5/6) | 100% (4/4) | 50% (1/2) | 62% | 0,71 | 2 | 1 | 12,8 s |
| scan_005 | `claude-sonnet-5-5` | 67% (4/6) | 100% (4/4) | 0% (0/2) | 57% | 0,62 | 2 | 1 | 7,3 s |
| scan_005 | `gemini-3.1-flash-lite` | 67% (4/6) | 100% (4/4) | 0% (0/2) | 80% | 0,73 | 0 | 1 | 7,4 s |
| scan_005 | `gemini-3.1-flash-lite` | 83% (5/6) | 100% (4/4) | 50% (1/2) | 62% | 0,71 | 1 | 2 | 6,7 s |
| scan_005 | `gemini-3.6-flash` | 67% (4/6) | 100% (4/4) | 0% (0/2) | 67% | 0,67 | 2 | 0 | 63,9 s |
| scan_006 | `claude-haiku-5-5` | 35% (11/31) | 52% (11/21) | 0% (0/6) | 92% | 0,51 | 1 | 0 | 14,2 s |
| scan_006 | `claude-haiku-5-5` | 42% (13/31) | 62% (13/21) | 0% (0/6) | 87% | 0,57 | 2 | 0 | 14,9 s |
| scan_006 | `claude-sonnet-5-5` | 35% (11/31) | 48% (10/21) | 17% (1/6) | 79% | 0,49 | 3 | 0 | 8,6 s |
| scan_006 | `gemini-3.1-flash-lite` | 35% (11/31) | 52% (11/21) | 0% (0/6) | 92% | 0,51 | 1 | 0 | 6,9 s |
| scan_006 | `gemini-3.1-flash-lite` | 42% (13/31) | 62% (13/21) | 0% (0/6) | 100% | 0,59 | 0 | 0 | 4,9 s |
| scan_006 | `gemini-3.6-flash` | 55% (17/31) | 71% (15/21) | 33% (2/6) | 100% | 0,71 | 0 | 0 | 68,9 s |
| scan_007 | `claude-haiku-5-5` | 16% (4/25) | 22% (4/18) | 0% (0/3) | 57% | 0,25 | 3 | 0 | 11,2 s |
| scan_007 | `claude-haiku-5-5` | 16% (4/25) | 22% (4/18) | 0% (0/3) | 57% | 0,25 | 3 | 0 | 13,0 s |
| scan_007 | `claude-sonnet-5-5` | 28% (7/25) | 39% (7/18) | 0% (0/3) | 78% | 0,41 | 2 | 0 | 8,6 s |
| scan_007 | `gemini-3.1-flash-lite` | 24% (6/25) | 33% (6/18) | 0% (0/3) | 75% | 0,36 | 2 | 0 | 9,9 s |
| scan_007 | `gemini-3.1-flash-lite` | 24% (6/25) | 33% (6/18) | 0% (0/3) | 60% | 0,34 | 4 | 0 | 5,5 s |
| scan_007 | `gemini-3.6-flash` | 40% (10/25) | 50% (9/18) | 33% (1/3) | 71% | 0,51 | 4 | 0 | 27,0 s |

## Najczęstsze błędy

W nawiasie: w ilu przebiegach (gdy więcej niż w jednym).

**`claude-haiku-5-5`**

- Pominięte: ser żółty (10), ketchup (8), ser pleśniowy (6), masło (6), serek wiejski (6), musztarda (6), oliwa z oliwek (6), sos sojowy (6)
- Halucynacje: kapusta (2), pomidor (2), ketchup (2), oliwa z oliwek (2), śmietanka 30% (2), sok pomarańczowy (2), mleko, czosnek
- Duplikaty: musztarda (2)

**`claude-sonnet-5-5`**

- Pominięte: ser żółty (4), masło (4), ketchup (4), ser pleśniowy (3), serek wiejski (3), musztarda (3), mleko (3), oliwa z oliwek (3)
- Halucynacje: margaryna (2), oliwa z oliwek, ocet balsamiczny, koncentrat pomidorowy, serek śmietankowy, szynka
- Duplikaty: majonez

**`gemini-3.1-flash-lite`**

- Pominięte: musztarda (11), ketchup (10), oliwa z oliwek (10), ser żółty (10), majonez (7), mleko (7), serek wiejski (6), ostry sos (6)
- Halucynacje: jogurt naturalny (4), czarne oliwki (3), szynka (3), ser żółty (3), cebula (2), boczek (2), śmietanka 30% (2), pomidory z puszki
- Duplikaty: musztarda (2), śmietana 18%, majonez

**`gemini-3.6-flash`**

- Pominięte: masło (6), serek wiejski (4), ketchup (4), musztarda (4), oliwa z oliwek (4), ser żółty (4), mleko (3), syrop klonowy (3)
- Halucynacje: pierś z kurczaka, oliwa z oliwek, kapusta, szynka, margaryna, olej roślinny, śmietanka 30%, sok pomarańczowy
- Duplikaty: musztarda
