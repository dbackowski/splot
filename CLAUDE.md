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
  Generator musi dawać tę samą łamigłówkę w Node i w przeglądarce: nie wywołuj `R()` w komparatorze `sort` (wynik zależy
  od implementacji sortowania w silniku JS) – najpierw wylosuj klucze albo tasuj Fisherem–Yatesem.
- Poprawki jakości danych (złe zdrobnienia, dziwne synonimy, obraźliwe słowa) są w `data_build/build.py` (BAD_ROOTS,
  ręczna lista ZEN, BAD_WORDS, filtr homografów i sprawdzenie w korpusie KWJP – `kwjp_lemma.json` z `kwjp.py` – z wyjątkami w KEEP) i `data_build/export.py` (BLOCK dla ZDR, BLOCK_REL – ręcznie przejrzane złe pary dowolnego typu, HIP_GENERAL – zbyt ogólne
  słowa nadrzędne, filtr części mowy z `kwjp_pos.json`, progi Słowosieci);
  potem uruchom ponownie `export.py`. Środowisko: `morfeusz2` wymaga Pythona ≥3.10 (`python3.12 -m venv data_build/venv`).
- Po każdej zmianie danych uruchom `node web/test_data.js` (musi przejść). Każdy zgłoszony błąd danych (złe słowo/para,
  np. „post → posta → posty” z łamigłówki 2-bvg6te) dopisz do BAD, a słowa, które poprawka mogłaby przypadkiem wyciąć, do GOOD.
- Przy zmianie filtrów porównaj stare i nowe `vocab.json`/`splot-data.json` (lista usuniętych słów i par) i przejrzyj ją,
  zanim zapiszesz wynik – reguły na Morfeuszu łatwo wycinają prawdziwe słowa (np. „muzyk” to też D. lm. od „muzyka”).

## Znane słabe punkty / pomysły
- Słowosieć łączy znaczenia, a gracz widzi słowa: pary dla rzadkiego znaczenia (ciało = organ) blokuje BLOCK_REL; przy
  przeglądzie patrz na pary, które łamigłówki faktycznie używają: `node web/used_pairs.js [TYP …]` (po zmianie danych
  pojawiają się nowe, więc przegląd powtarzaj, aż lista będzie czysta).
- DOK pochodzi tylko z relacji ASP Słowosieci plus krótka lista DOK_CUR w `build.py`. Reguła „przedrostek + czasownik”
  dawała ~400 par zmieniających znaczenie (pisać → podpisać, móc → pomóc) i została usunięta.
- Rymy są ograniczone do 2 na łamigłówkę.
- Trudność: `steps()` w `engine.js` modeluje gracza (w każdej rundzie wpisuje słowa wynikające wprost z wypełnionych
  sąsiadów; `chain` = rundy, w których trzeba rozumować łańcuchowo). Łatwy ma `chain: 0` (w razie potrzeby generator
  dokłada podane słowo), Trudny `chain: 1`, Średni bez wymagań. Dalszy krok: ocena z liczby kandydatów, typów i rzadkości słów.
- Tylko 37 stopni wyższych i brak typu „młode zwierzęcia” (za mało par po filtrowaniu).
- Rozkład typów ogranicza liczba par, nie wagi w TYPES: ZEN, STW, WSP, ZDR ma ~1% słów. Dlatego słowo pochodne
  typów `der` (ZDR, ZEN, STW) może mieć rangę do 3× limitu poziomu. Preferowanie przy wzroście słów z rzadkimi
  relacjami prawie nic nie dawało i zmniejszało liczbę różnych słów.
- Powtarzalność: na 1200 łamigłówek ~2800 różnych słów, najczęstsze (okres, pora) w ~3,5% plansz – to węzły z wieloma
  relacjami. Ważenie wyboru słów przez 1/(1+stopień)^p (też tylko dla słowa startowego) NIE pomaga: mniej różnych słów,
  pojawiają się nowe skupiska (stąd/skąd/dokąd). Słowa o małym stopniu kończą się ślepym zaułkiem.
