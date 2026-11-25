# Splot – notatki dla Claude

Polska gra logiczna z siecią słów (teksty interfejsu są po polsku; z użytkownikiem rozmawiaj w języku, którego używa).

## Jak to działa
- `web/engine.js` definiuje TYPY połączeń. Algorytmiczne (ANA, WSP, ADD, SWP, RYM, ZAW) są liczone z map
  indeksów; leksykalne (ZDR, MN, DLM, ZEN, DOK, SYN, ANT, HIP, STW) pochodzą z `data.rel` jako pary indeksów.
  Symetryczne typy leksykalne (`dir: 0`) są odbijane przy budowie indeksu.
- `generate(X, seed, level)`: rozrasta drzewo na siatce 3-kolumnowej od losowego słowa startowego (deterministycznie dla danego seeda),
  dodaje krawędzie tworzące pętle między sąsiednimi niepołączonymi węzłami, a następnie odsłania słowa „podane”, aż propagacja
  spójności łukowej (`propagate`) zostawi dokładnie jednego kandydata na węzeł. Przekątne w tym samym kwadracie siatki są zabronione (bez skrzyżowań).
- `splot-data.json`: `words` (rozdzielone znakiem nowej linii, posortowane wg częstości = ranga), `nice` (dla każdego słowa: 2 = dobra forma podstawowa,
  1 = osiągalne tylko przez relację gramatyczną, 0 = tylko poprawna odpowiedź), `lem` (szesnastkowy id lematu dla słowa, używany do blokowania
  połączeń słownych między formami tego samego lematu), `rel` (typ -> płaska lista indeksów [od,do,…]).
- Gracz wygrywa DOWOLNYM przypisaniem, w którym wszystkie słowa są w słowniku i wszystkie połączenia są spełnione.
- Kody łamigłówek: `<level>-<seed>` (losowe) i `d<level>-<yyyymmdd>` (dzienne), zapisywane w hashu URL.

## Praca
- Po edycji `web/page.html` lub `web/engine.js` uruchom `python3 web/assemble.py`, żeby przebudować `splot.html`.
- Zmiany w generatorze sprawdzaj przez `node web/test_generator.js` (patrz na porażki, czasy, rozkład typów, jakość przykładów).
- Poprawki jakości danych (złe zdrobnienia, dziwne synonimy, obraźliwe słowa) są w `data_build/build.py` (BAD_ROOTS,
  ręczna lista ZEN) i `data_build/export.py` (lista BLOCK dla ZDR, progi i filtry Słowosieci); potem uruchom ponownie `export.py`.

## Znane słabe punkty / pomysły
- Niektóre synonimy ze Słowosieci to bliskoznaczniki (np. minuta = sekunda); przydałaby się edytowalna lista blokad.
- Rymy są ograniczone do 2 na łamigłówkę; trudność można by mierzyć liczbą kroków propagacji.
- Tylko 37 stopni wyższych i brak typu „młode zwierzęcia” (za mało par po filtrowaniu).
