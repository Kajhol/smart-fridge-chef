# Architektura Smart Fridge Chef

Ten dokument opisuje, z jakich części składa się projekt, co każda z nich robi i jak przepływają dane: od zdjęcia lodówki do przepisu na ekranie telefonu. Trudniejsze pojęcia są wyjaśnione w [słowniczku](#słowniczek) na końcu. Uzasadnienia decyzji są w [specyfikacji](specyfikacja.md) (numery D-001, D-002…), a liczby z pomiarów w [wynikach](wyniki-zbiorcze.md).

## 1. W jednym akapicie

Użytkownik robi telefonem trzy zdjęcia lodówki: drzwi, górnych półek i dolnych półek. Aplikacja wysyła je do naszego serwera (backendu). Serwer przekazuje zdjęcia do gotowego modelu AI, który rozpoznaje obrazy (Vision LLM, domyślnie Google Gemini), i dostaje listę produktów. Użytkownik poprawia tę listę w aplikacji. Potem serwer szuka w bazie ok. 5,8 tys. przepisów z serwisu Food.com takich, które da się zrobić z tej lodówki i które pasują do alergii użytkownika. Drugi model AI wybiera z nich 3 najciekawsze i tłumaczy je na polski. Osobna część projektu mierzy, jak dobrze model rozpoznaje produkty: porównuje jego odpowiedź z listą spisaną ręcznie przez człowieka.

## 2. Z czego się składa

```mermaid
flowchart LR
    subgraph Telefon
        A["Aplikacja mobilna<br/>(Expo, TypeScript)"]
    end
    subgraph Laptop["Laptop (backend)"]
        B["Serwer FastAPI<br/>(Python)"]
        D[("Słownik składników<br/>ingredients.json")]
        E[("Baza przepisów<br/>recipes.sqlite")]
        F[("Skany do ewaluacji<br/>data/scans/")]
    end
    subgraph Internet["Usługi w internecie"]
        G["Vision LLM<br/>(Gemini)"]
        H["LLM do przepisów<br/>(Gemini albo Groq)"]
    end
    A -- "zdjęcia, lista produktów, profil" --> B
    B -- "lista produktów, przepisy" --> A
    B --> G
    B --> H
    B --- D
    B --- E
    B --- F
```

Projekt ma trzy części.

| Część | Gdzie działa | Co robi | Kod |
|---|---|---|---|
| **Aplikacja mobilna** | telefon, w aplikacji Expo Go | Robi zdjęcia, pokazuje listę produktów do poprawienia, przepisy i profil użytkownika. Sama **nie** rozmawia z AI. | `mobile/` |
| **Backend** | laptop (serwer w Pythonie) | Przyjmuje zdjęcia, woła modele AI, szuka przepisów w bazie, zapisuje skany do ewaluacji. Tylko on zna klucze API. | `src/smart_fridge_chef/` |
| **Usługi zewnętrzne** | serwery Google (Gemini) i Groq | Gotowe modele AI, które wywołujemy przez internet. Niczego nie trenujemy sami (D-002). | — |

**Dlaczego aplikacja nie łączy się z AI bezpośrednio?** Żeby użyć Gemini, trzeba wysłać klucz API (to coś jak hasło do płatnego konta). Gdyby klucz był w aplikacji, każdy mógłby go z niej wyciągnąć i używać na nasz koszt. Dlatego klucz zna tylko backend, a aplikacja zna tylko adres backendu (D-005, uwaga prowadzącego).

## 3. Co się dzieje, gdy użytkownik korzysta z aplikacji

```mermaid
sequenceDiagram
    actor U as Użytkownik
    participant A as Aplikacja
    participant B as Backend
    participant V as Vision LLM
    participant L as LLM przepisów
    U->>A: robi 3 zdjęcia (drzwi, półki górne, półki dolne)
    A->>B: POST /scan (zdjęcia + strefy)
    B->>V: zdjęcia + instrukcja + słownik składników
    V-->>B: lista produktów (JSON)
    B-->>A: lista produktów
    U->>A: poprawia listę (usuwa, dopisuje, zmienia ilości)
    U->>A: „Szukaj przepisów”
    A->>B: POST /recipes (lista + profil: alergie, czas…)
    B->>B: filtr i ranking przepisów w bazie (SQL)
    B->>L: 20 najlepszych kandydatów
    L-->>B: wybrane 3 przepisy, tłumaczenia
    B-->>A: 3 przepisy po polsku, pytania „Masz X?”, lista zakupów
```

Krok po kroku:

1. **Zdjęcia.** Aplikacja prowadzi przez trzy strefy lodówki po kolei: drzwi, półki górne, półki dolne (D-001). Przy każdej jest podpowiedź, co sfotografować. Zdjęcie można zrobić aparatem albo wybrać z galerii, obejrzeć i powtórzyć.
2. **Rozpoznanie** (`POST /scan`). Backend sprawdza, czy pliki to naprawdę zdjęcia (najwyżej 8 zdjęć po 15 MB), zmniejsza je i wysyła do Vision LLM. Odpowiedź to lista produktów (szczegóły w punkcie 4). Z domyślnym modelem trwa to ok. 4 sekund.
3. **Korekta.** Model się myli, więc użytkownik dostaje listę do poprawienia: zmienia ilości, usuwa to, czego nie ma, dopisuje to, czego model nie zobaczył. Przy zmianie nazwy wyszukuje produkt w słowniku. Jeśli produktu nie ma w słowniku, może wybrać zamiennik (np. „mandarynka” → „pomarańcza”) albo dodać nowy produkt (D-011).
4. **Przepisy** (`POST /recipes`). Aplikacja wysyła poprawioną listę i profil użytkownika (alergie, składniki, których nie je, maksymalny czas, trudność, liczba porcji). Backend zwraca do 3 przepisów po polsku (szczegóły w punkcie 5).
5. **(Opcjonalnie) zapis do ewaluacji** (`POST /scans`). Po korekcie można zapisać skan jako przykład testowy: zdjęcia, odpowiedź modelu i poprawioną listę (punkt 6).

## 4. Rozpoznawanie produktów (część „vision”)

Kod: `src/smart_fridge_chef/vision/`.

### 4.1. Słownik składników: wspólny język całego projektu

Plik `src/smart_fridge_chef/data/ingredients.json` zawiera 128 składników. Każdy ma:

- **ID** po angielsku, np. `butter`. Tego ID używa cały system.
- nazwę po polsku (`masło`) i po angielsku,
- jednostkę: sztuki (`pcs`), gramy (`g`) albo mililitry (`ml`),
- alergeny (np. masło → `milk`),
- **aliasy**: inne angielskie nazwy z przepisów (`unsalted butter` → `butter`).

Dzięki słownikowi „masło” rozpoznane na zdjęciu i „unsalted butter” z amerykańskiego przepisu to ten sam składnik `butter`, więc da się je porównać. Bez wspólnego słownika trzeba by porównywać teksty, a to się myli („ser żółty” a „cheddar cheese”).

### 4.2. Co dokładnie wysyłamy do modelu

1. **Zdjęcia, zmniejszone** (`vision/images.py`). Każde zdjęcie jest obracane według informacji z aparatu (EXIF, żeby nie było „do góry nogami”), zmniejszane tak, żeby dłuższy bok miał najwyżej 1500 pikseli, i zapisywane jako JPEG. Mniejsze zdjęcie to szybsza i tańsza odpowiedź, a etykiety dalej da się przeczytać.
2. **Podpis przy każdym zdjęciu**, np. „Photo 1, zone: door”, żeby model wiedział, którą część lodówki widzi.
3. **Instrukcja** (prompt, `vision/prompt.py`), m.in.:
   - wypisz każdy produkt spożywczy, który widzisz,
   - dla każdego podaj ID ze słownika (albo `null`, jeśli go nie ma w słowniku), krótki polski opis z marką, ilość i jednostkę,
   - jeśli ten sam produkt widać na dwóch zdjęciach, policz go raz (problem duplikatów, uwaga prowadzącego),
   - wypisuj tylko to, co widać, nie zgaduj produktów schowanych,
   - oceń pewność: `high` / `medium` / `low`,
   - pomijaj wodę i rzeczy niejadalne.
4. **Cały słownik** dopisany do instrukcji (ID, nazwa, jednostka), żeby model wybierał ID z naszej listy.
5. **Wymagany format odpowiedzi** (JSON Schema, `vision/schema.py`). Model musi zwrócić JSON o dokładnie takiej budowie:

```json
{"items": [
  {"ingredient_id": "milk", "label": "mleko UHT 1,5% 1 l", "quantity": 1000, "unit": "ml", "confidence": "high"},
  {"ingredient_id": null, "label": "dżem truskawkowy", "quantity": 1, "unit": "pcs", "confidence": "medium"}
]}
```

Backend sprawdza odpowiedź biblioteką Pydantic. Jeśli model zwróci coś niezgodnego z formatem, użytkownik dostaje błąd 502, a nie zepsute dane.

### 4.3. Poprawianie ID po odpowiedzi

Model czasem zwraca ID, którego nie ma w słowniku, ale które jest aliasem (np. `eggs` zamiast `egg`). Funkcja `normalize_ids` (`vision/client.py`) zamienia takie ID na właściwe. Surową odpowiedź modelu też zapisujemy (`raw_*.json`), żeby w ewaluacji było widać, co zrobił model, a co poprawił kod.

### 4.4. Różne modele

Model wybieramy nazwą. Kod sam dobiera dostawcę po początku nazwy:

| Nazwa zaczyna się od | Dostawca | Plik |
|---|---|---|
| `gemini-` | Google Gemini | `vision/gemini_provider.py` |
| `gpt-` | OpenAI | `vision/openai_provider.py` |

W aplikacji model ustawia zmienna `VISION_MODEL` w pliku `.env` (domyślnie `gemini-3.1-flash-lite`: szybki i tani). Do porównań jest skrypt `uv run scan <folder> --model <nazwa>`. Każdy dostawca dostaje te same zdjęcia, tę samą instrukcję i ten sam wymagany format, więc wyniki da się uczciwie porównać.

## 5. Przepisy (część „recipes”)

Kod: `src/smart_fridge_chef/recipes/`.

### 5.1. Skąd są przepisy

Z publicznego zbioru Food.com (Majumder i in., EMNLP 2019), z dwóch plików: kroki, czas i kalorie z Kaggle, a ilości składników i liczba porcji z wersji opracowanej na Hugging Face (D-010). Danych nie ma w repozytorium ze względu na licencję. Każdy pobiera je sam (instrukcja w README).

**Import** (`uv run import-recipes`, `recipes/importer.py`) robi się raz. Zamienia każdy składnik przepisu na ID ze słownika (przez aliasy) i zapisuje wynik w bazie SQLite (`data/recipes.sqlite`, jeden plik). Do bazy trafiają **tylko przepisy, których wszystkie składniki są w słowniku** i które mają ilości. Inaczej nie dałoby się sprawdzić, czy użytkownik ma wszystko. Na kopii zbioru, której używamy (87 862 przepisy), zostaje 5 823 przepisy. Pełny zbiór z Kaggle (ok. 231 tys.) powinien dać ok. 2,5 razy więcej. Przy imporcie liczymy też alergeny każdego przepisu (tabela `recipe_allergens`).

Tabele w bazie: `recipes` (tytuł, kroki, czas, trudność, kcal, ocena), `recipe_ingredients` (które składniki ma przepis), `ingredients` (słownik), `pantry_staples` (podstawy, które każdy ma w szafce: sól, pieprz, woda, olej, oliwa) i `recipe_allergens`.

### 5.2. Najpierw filtr w bazie, bez AI

To uwaga prowadzącego: samo AI źle dopasowuje przepisy do listy składników, więc najpierw filtrujemy zwykłym zapytaniem do bazy (SQL), a AI używamy dopiero do wyboru i opisu (D-004, D-012). Kod: `recipes/search.py`.

Przepis przechodzi filtr, jeśli:

- **brakuje najwyżej 2 składników** (sól, pieprz, olej itp. się nie liczą),
- ma co najmniej 3 główne składniki i co najmniej 2 z nich są w lodówce (żeby nie wygrywało „jajko na twardo”),
- **nie zawiera alergenu z profilu** ani składnika, którego użytkownik nie je,
- nie jest trudniejszy ani dłuższy, niż użytkownik ustawił.

Przepisy, które przeszły, są **układane w ranking**: +1 punkt za każdy składnik z lodówki, −1,5 za każdy brakujący. Przy remisie wygrywa ten z mniejszą liczbą braków, potem ten z lepszą oceną użytkowników Food.com. Zapytanie trwa ok. 20 ms.

### 5.3. Potem AI: wybór, opis, tłumaczenie

Kod: `recipes/chef.py` (logika) i `recipes/llm.py` (wywołania modeli). Model ustawia zmienna `RECIPE_MODEL` (domyślnie Gemini, można też Groq albo lokalną Ollamę). Opis decyzji: D-013.

1. **Wybór.** LLM dostaje 20 najlepszych kandydatów z rankingu, zawartość lodówki i listę zakazanych składników. Wybiera 3 różne dania (nie trzy omlety) i do każdego pisze 1–2 zdania po polsku, dlaczego pasuje.
2. **Tłumaczenie.** Każdy z 3 przepisów jest tłumaczony na polski w osobnym wywołaniu. Trzy wywołania idą równolegle, żeby było szybciej.
3. **Przepis od AI.** Jeśli żaden przepis z bazy nie przeszedł filtra, LLM pisze własny, ale tylko z dozwolonych składników z lodówki. Taki przepis ma w aplikacji osobną plakietkę.

**Kod sprawdza każdą odpowiedź AI**, bo AI potrafi się pomylić albo coś wymyślić:

- ID przepisu spoza listy kandydatów jest odrzucane, a puste miejsce zajmuje następny przepis z rankingu,
- tekst od AI jest przeszukiwany pod kątem nazw zakazanych składników, także w odmianie („jajko” łapie „jajka”). Trafienie oznacza opis z szablonu albo odrzucony przepis,
- jeśli tłumaczenie zmieniło liczbę kroków albo liczby w ilościach, zostaje oryginał po angielsku (ilość jest ważniejsza niż język).

**Gdy AI nie działa** (brak klucza, limit zapytań, awaria, brak odpowiedzi po 15 sekundach), endpoint i tak odpowiada: 3 najlepsze przepisy z rankingu, po angielsku, z opisem z szablonu („Masz 3 z 4 głównych składników. Brakuje: cebula.”). Przy chwilowym przeciążeniu (błąd 429 albo 5xx) próbujemy do 3 razy z rosnącą przerwą.

### 5.4. Pytania i lista zakupów

Obie rzeczy liczy kod, bez AI (`recipes/questions.py`, D-015):

- **„Masz X?”**: do 3 produktów, które odblokowałyby najwięcej przepisów. Przydaje się, gdy skan czegoś nie zobaczył.
- **Lista zakupów**: brakujące składniki z 3 zwróconych przepisów, każdy raz, z informacją, do którego przepisu jest potrzebny. W aplikacji można ją udostępnić (np. wysłać SMS-em).

## 6. Ewaluacja: jak mierzymy jakość

To według prowadzącego „najmocniejsza część projektu”. Kod: `src/smart_fridge_chef/evaluation.py` i `eval_report.py`. Reguły: D-003.

### 6.1. Zbiór testowy

Jeden **skan** to jeden folder `data/scans/scan_NNN/` z:

- **zdjęciami** jednej lodówki (3–4 strefy). Zdjęcia są poza gitem, trzymamy je na wspólnym Dysku,
- **ręczną listą** `ground_truth.json`: co naprawdę jest w lodówce i ile. Spisuje ją człowiek przy otwartej lodówce, a ilości przepisuje z opakowań. Przy każdym produkcie zaznacza, jak go widać na zdjęciach: `visible` (widać), `partial` (częściowo zasłonięty) albo `hidden` (schowany, na zdjęciu go nie ma),
- **odpowiedziami modeli** `pred_*.json` (każdy przebieg osobno, z datą w nazwie) i metrykami `metrics_*.json`.

Skan można zrobić z aplikacji (przycisk „Zapisz skan”) albo ręcznie: zdjęcia w folderze, ręczna lista w pliku, potem `uv run scan data/scans/scan_NNN --model ...`.

### 6.2. Metryki prostymi słowami

Porównujemy odpowiedź modelu z ręczną listą, **tylko dla produktów ze słownika** (produkty spoza słownika i tak nie trafią do przepisów).

| Metryka | Pytanie, na które odpowiada | Przykład |
|---|---|---|
| **Recall** (czułość) | Jaką część produktów z lodówki model znalazł? | W lodówce jest 18 produktów, model znalazł 13 → 72% |
| **Recall: widoczne / częściowo / schowane** | To samo, osobno dla każdego stopnia zasłonięcia | Widoczne 92%, częściowo zasłonięte 33% |
| **Precision** (precyzja) | Jaka część tego, co model podał, naprawdę jest w lodówce? | Model podał 16 produktów, 13 się zgadza → 81% |
| **F1** | Jedna liczba łącząca recall i precision (średnia harmoniczna), od 0 do 1 | 0,76 |
| **Halucynacje** | Produkty, które model wymyślił, choć ich nie ma | „oliwa z oliwek” zamiast butelki wódki |
| **Duplikaty** | Ten sam produkt podany więcej razy, niż jest w lodówce (np. widoczny na dwóch zdjęciach) | musztarda ×2, a jest jedna |
| **Czas** | Ile sekund czekamy na odpowiedź | 4 s albo 47 s |

Recall mówi, **ile model gubi**, a precision mówi, **ile zmyśla**. Dokładnie o to pytał prowadzący.

### 6.3. Raport zbiorczy

`uv run eval-scans --out docs/wyniki-zbiorcze.md` bierze wszystkie skany i wszystkie zapisane odpowiedzi modeli i generuje jeden plik: opis zbioru, tabelę porównania modeli, tabelę każdego przebiegu i listę najczęstszych błędów (np. „Pominięte: masło (2), szczypiorek (2)”). Metryki są liczone od nowa z aktualnych ręcznych list, więc poprawka w liście od razu zmienia wynik. Wyniki z wielu skanów są **sumowane** (wszystkie znalezione / wszystkie oczekiwane), a nie uśredniane procentami, więc mały skan nie waży tyle samo co duży.

Opisy pomiarów i wnioski: [wyniki.md](wyniki.md). Ewaluacja przepisów (czy nigdy nie pojawia się alergen, czas, koszt, jakość tłumaczenia) to osobny skrypt `uv run eval-recipes` (D-014).

## 7. Najważniejsze decyzje w skrócie

| Decyzja | Dlaczego | Gdzie |
|---|---|---|
| Gotowy Vision LLM przez API, bez trenowania własnego modelu (np. YOLO) | Trenowanie wymaga tysięcy opisanych zdjęć. Gotowy model czyta też etykiety i marki. Prowadzący to zaakceptował. | D-002 |
| Kilka zdjęć strefami zamiast jednego | Na jednym zdjęciu całej lodówki produkty są małe i zasłonięte. Za to pojawia się ryzyko duplikatów, które mierzymy. | D-001 |
| Wspólny słownik składników | Pozwala porównać to, co widzi model, z tym, czego wymaga przepis, i z ręczną listą. | D-004 |
| Najpierw filtr SQL, AI tylko wybiera z gotowych kandydatów | AI nie może zaproponować przepisu z alergenem, bo takie odpadają, zanim AI je zobaczy. | D-004, D-012, D-013 |
| Klucze API tylko w backendzie | Z aplikacji da się je wyciągnąć. | D-005 |
| Użytkownik poprawia listę przed szukaniem przepisów | Model gubi zasłonięte produkty. Lepiej, żeby człowiek to poprawił, niż żeby przepisy były złe. | D-011 |
| Aplikacja w Expo (React Native, TypeScript) | Jeden kod na Androida i iPhone'a, testy na telefonie przez Expo Go bez publikowania w sklepie. | D-006 |

## 8. Mapa plików

```
smart-fridge-chef/
├── mobile/                       aplikacja na telefon (Expo, TypeScript)
│   ├── App.tsx                   ekran główny: stan aplikacji, przełączanie ekranów
│   └── src/
│       ├── api.ts                wszystkie połączenia z backendem
│       ├── ScanScreen.tsx        zdjęcia trzech stref i wysłanie do analizy
│       ├── ItemsEditor.tsx       lista produktów do poprawienia
│       ├── IngredientSheet.tsx   wyszukiwarka słownika, zamienniki, nowe produkty
│       ├── RecipesScreen.tsx     ekran przepisów, pytania, lista zakupów
│       ├── ProfileScreen.tsx     alergie i preferencje
│       └── EvaluationResult.tsx  wynik zapisu skanu do ewaluacji
├── src/smart_fridge_chef/        backend (Python)
│   ├── api.py                    serwer FastAPI: /health, /scan, /ingredients, /scans
│   ├── dictionary.py             wczytanie słownika
│   ├── data/ingredients.json     słownik 128 składników
│   ├── vision/                   rozpoznawanie: zdjęcia, prompt, dostawcy (Gemini, OpenAI)
│   ├── recipes/                  przepisy: import, wyszukiwanie SQL, AI, pytania, /recipes
│   ├── evaluation.py             metryki jednego skanu
│   ├── eval_report.py            raport zbiorczy (uv run eval-scans)
│   └── cli.py                    skan z linii poleceń (uv run scan)
├── tests/                        testy automatyczne backendu (uv run pytest)
├── data/scans/scan_NNN/          zbiór testowy: ręczne listy i odpowiedzi modeli
└── docs/                         specyfikacja, wyniki, ten dokument
```

## 9. Technologie

| Co | Czym | Po co |
|---|---|---|
| Backend | Python 3.12, FastAPI, Pydantic | serwer HTTP, sprawdzanie formatu danych |
| Paczki Pythona | uv | instalacja i uruchamianie (`uv sync`, `uv run …`) |
| Zdjęcia | Pillow | obrót, zmniejszanie, sprawdzanie, czy plik to obraz |
| Modele AI | `google-genai` (Gemini), `openai` (OpenAI, Groq, Ollama) | rozpoznawanie zdjęć i przepisy |
| Baza przepisów | SQLite | jeden plik, zapytania w SQL, bez osobnego serwera bazy |
| Aplikacja | Expo SDK 58, React Native, TypeScript | jeden kod na Androida i iOS |
| Testy | pytest (backend), `tsc` i ESLint (aplikacja) | sprawdzanie, że nic się nie zepsuło |

## Słowniczek

- **API**: sposób, w jaki jeden program prosi inny o coś przez internet. „Wołamy Gemini przez API” znaczy, że wysyłamy zapytanie do serwerów Google i dostajemy odpowiedź.
- **Klucz API**: tajny ciąg znaków, który identyfikuje nas u dostawcy (i za który dostawca nalicza opłaty). Trzymamy go w pliku `.env`, którego nie ma w repozytorium.
- **Backend**: program na serwerze (u nas na laptopie), z którym łączy się aplikacja. Użytkownik go nie widzi.
- **Endpoint**: jeden „adres” backendu, który robi jedną rzecz, np. `POST /scan` przyjmuje zdjęcia i zwraca produkty.
- **LLM** (duży model językowy): model AI, który rozumie i pisze tekst. **Vision LLM** rozumie też obrazy.
- **Prompt**: instrukcja, którą wysyłamy modelowi razem z danymi.
- **JSON**: prosty format zapisu danych tekstem, np. `{"ingredient_id": "milk", "quantity": 1000}`.
- **JSON Schema**: opis, jak musi wyglądać JSON (jakie pola, jakie typy). Wymuszamy go, żeby model nie odpowiadał luźnym tekstem.
- **Halucynacja**: coś, co model podał z pewnością, a czego nie ma.
- **SQL / SQLite**: język zapytań do bazy danych / baza danych w jednym pliku.
- **Ground truth (ręczna lista)**: prawidłowa odpowiedź spisana przez człowieka, z którą porównujemy model.
- **Przebieg**: jedno puszczenie modelu na jednym skanie. Ten sam skan można puścić kilka razy albo różnymi modelami.
