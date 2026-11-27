# Splot

**[▶ Zagraj w przeglądarce](https://dbackowski.github.io/splot/)**

Logiczna łamigłówka na sieci polskich słów. Każda plansza jest generowana na bieżąco ze słownika ok. 43 tys. słów:
uzupełnij puste pola tak, żeby zachodziło każde połączenie (anagram, ≈1 litera, zdrobnienie, dopełniacz liczby mnogiej,
antonim, rodzaj, …). Każda wygenerowana łamigłówka ma dokładnie jedno rozwiązanie, do którego da się dojść samą dedukcją.

## Gra lokalnie

```bash
cd web
python3 assemble.py
python3 -m http.server 8000
```
Otwórz http://localhost:8000/ (strona pobiera `splot-data.json`, więc trzeba ją serwować przez http, a nie otwierać jako plik).

## GitHub Pages

Workflow `.github/workflows/pages.yml` przy każdym pushu na `main` uruchamia `assemble.py` i publikuje
`index.html` razem z `splot-data.json`. Jednorazowo trzeba w ustawieniach repo (Settings → Pages) ustawić
Source na „GitHub Actions”. Gra jest pod https://dbackowski.github.io/splot/.

## Struktura

| Ścieżka | Co to jest |
|---|---|
| `web/page.html` | Interfejs (HTML/CSS/JS). Znacznik `/*ENGINE*/` jest zastępowany zawartością `engine.js`. |
| `web/engine.js` | Indeks słów, sprawdzanie relacji, generator łamigłówek i solver oparty na spójności łukowej. Działa w przeglądarce i w Node. |
| `web/splot-data.json` | Zbudowany słownik i relacje (wynik `data_build/export.py`). |
| `web/assemble.py` | Buduje `splot.html` (do publikacji) i `index.html` (lokalnie i na GitHub Pages). |
| `web/test_generator.js` | `node web/test_generator.js` – generuje po 60 łamigłówek na poziom, wypisuje przykłady, czasy i liczbę połączeń każdego typu. |
| `data_build/` | Skrypty Pythona, które tworzą `splot-data.json`. |

## Przebudowa danych

```bash
cd data_build
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
./venv/bin/python build.py     # słownictwo (SGJP przez Morfeusza + wordfreq) i relacje gramatyczne -> rel.json, vocab.json (wolne, ok. 10 min)
./venv/bin/python export.py    # dołącza pary ze Słowosieci, filtruje, zapisuje ../web/splot-data.json
```
`rel.json`, `vocab.json` i `plwn/plwn_rel.json` są w repozytorium, więc samo `export.py` działa bez pobierania czegokolwiek.

Żeby od zera odtworzyć `plwn/plwn_rel.json`, pobierz plWordNet 4.5 (`wordnet_work_4_5.zip`, 465 MB) z
https://clarin-pl.eu/dspace/handle/11321/834 do `data_build/plwn/wn.zip`, a potem w katalogu `data_build`:
```bash
python3 parse.py     # strumieniowo czyta zrzut MySQL -> plwn/*.tsv
python3 extract.py   # -> plwn/plwn_rel.json
```

## Źródła danych i licencje
- SGJP przez Morfeusza 2 (IPI PAN), licencja BSD – formy wyrazów i znaczniki gramatyczne.
- Słowosieć / plWordNet 4.5 (Politechnika Wrocławska), licencja plWordNet – synonimy, antonimy, hiperonimy, zdrobnienia, odpowiedniki żeńskie, pary aspektowe.
- wordfreq (CC BY-SA 4.0) – częstości słów.
