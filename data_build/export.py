import json, wordfreq
rel=json.load(open('rel.json')); V=json.load(open('vocab.json'))
BLOCK="""ara arka,autor autorek,baja bajeczka,baja bajka,beka beczka,bela belka,boja bójka,bor borek,brat bratek,budyń budynek,but butik,cyc cycek,czop czopek,człon członek,dar darek,dupa dupka,dusz duszek,gnój gnojek,gra gruszka,graf grafik,grosz groszek,guz guzik,gęba gąbka,hala halka,jar jarek,kanon kanonik,katol katolik,kita kitka,klata klatka,kler kleryk,klin klinik,kod kodek,kola kolka,komora komórka,kora korka,kota kotka,kur kurek,kuzyna kuzynka,kół kołek,lin linek,maca macka,mag magik,maja majka,mara marka,masa maseczka,masa maska,mata matka,mazur mazurek,meta metka,mnich mniszek,mrok mroczek,męka mączka,nauka nauczka,obrzęd obrządek,odłam odłamek,pac paczek,paka paczka,pal paluszek,pan panek,papa papka,para parka,pała pałka,pała pałeczka,pięta piątka,piła piłka,piła piłeczka,pion pionek,płacz płaczek,płata płatka,proba próbka,próba próbka,prom promyk,przód przodek,pudel pudelek,pęk pączek,robota robótka,rola rolka,róż rożek,seta setka,siła siłka,sit sitek,skok skoczek,spis spisek,sprawa sprawka,spód spodek,stan stanik,sznura sznurka,szopa szopka,sztuka sztuczka,szyba szybka,szyna szynka,sąsiad sąsiadek,takt taktyk,tara tarka,tlen tlenek,ton tonik,tur turek,tyka tyczka,tłum tłumik,ustawa ustawka,waga ważka,wiece wieczko,wierch wierszyk,wróg wróżek,wymowa wymówka,wypad wypadek,wyrzut wyrzutek,występ występek,wóda wódka,wójt wojtek,zad zadek,zastawa zastawka,łat łatek,łup łupek,ziom ziomek,tył tyłek,tył tyłeczek,tyłek tyłeczek,dziad dziadek,czara czarka,potrawa potrawka,poprawa poprawka,wyprawa wyprawka,zabawa zabawka,wnuka wnuczka,dąbrowa dąbrówka,klata klatka,księga książka,morda mordka,wór woreczek,wór worek,kawał kawałek,karta kartka,robak robaczek,dom domina,plac placek,rana ranka,król królik,grosz groń,prasa praska,ruda rudka,litr literek,organ organek,stół stołek,majdan majdanek,ostrów ostrówek,baran kożuch,stok stoczek,siku siusiu,głód głodek,metal metalik,karzeł karlik,sieć siatka,kanapa kanapka,babka babcia,smok smoczek"""
B={tuple(p.split()) for p in BLOCK.split(',')}
# Bad pairs of any type, one per line "TYPE a b" (symmetric SYN/ANT are blocked both ways). Reviewed by hand from the
# pairs that puzzles actually use; web/test_data.js reads this list and checks that every entry stays out of the data.
BLOCK_REL="""
SYN jakiś który
SYN jaki który
SYN ciało organ
SYN czoło przód
SYN cześć godność
SYN marka opinia
SYN aparat telefon
SYN dany ten
SYN drugi odwrotny
SYN stadium tura
SYN fajny równy
SYN pakiet plik
SYN center środkowy
SYN ambicja godność
SYN ambicja cześć
SYN pogrążyć zgubić
SYN kasta mafia
SYN odczyt referat
SYN nuta odcień
SYN bojkot sabotaż
SYN nerw talent
SYN drag narkotyk
SYN dojść dołączyć
ANT kawał krok
ANT cisza wiatr
ANT piekło ziemia
ANT okładka wkład
ANT centrala teren
ANT drugi jeden
ANT dawno nowo
ANT daleko krótko
ANT rzadko ściśle
ANT gest mina
ANT chory normalny
ANT ostry słodki
ANT spokojny szybki
ANT studium zarys
ANT długi szybki
ANT spać uważać
ANT działać stać
ANT spokojny żywy
ANT długo szybko
ANT końcówka temat
ANT pięta top
ANT kapelusz trzon
ANT biały czerwony
ANT sejm senat
ANT miejski sportowy
ANT puścić zachować
ANT podnieść porzucić
ANT oczko podkład
ANT ojciec ojczym
ANT chwalić jeździć
ANT spokój wstrząs
ANT koza kozioł
ANT pies suka
ANT czarny różowy
ANT czarny żółty
ANT stawiać walić
ANT korpus skrzydło
ANT jeździć zostawać
ANT lekki silny
HIP projekt chęć
HIP plan chęć
HIP czoło strona
HIP zero brak
HIP zajęcie użycie
HIP marsz krok
HIP wkład suma
HIP udział suma
HIP nic brak
HIP tytuł imię
HIP status waga
HIP pozycja waga
HIP początek miejsce
HIP stolica zarząd
HIP udział kwota
HIP trend praktyka
HIP data okres
HIP szkoła siedziba
HIP trend metoda
HIP święto okres
HIP liga zbiór
HIP egzamin etap
HIP wiara postawa
HIP święty martwy
HIP koniec miejsce
HIP stolica centrala
HIP błąd rezultat
HIP urząd ciało
HIP sygnał wieść
HIP piękno magia
HIP religia myśl
HIP wymiar waga
HIP wywiad sondaż
HIP teraz chwila
HIP reakcja wyraz
HIP teren poziom
HIP porządek stan
HIP ciepło pogoda
HIP nurt praktyka
HIP egzamin faza
HIP święty zmarły
HIP koniec część
HIP standard model
HIP funkcja status
HIP wpis opłata
HIP opcja zespół
HIP agencja siedziba
HIP prasa maszyna
HIP przekaz proces
HIP pomoc środek
HIP kopalnia robota
HIP boom ewolucja
HIP wojewoda organ
HIP zasada trzon
HIP dół część
HIP szczyt koniec
HIP nieznane obszar
HIP pan rządzący
HIP wywiad ankieta
HIP egzamin stadium
HIP decyzja dokument
HIP granica koniec
HIP technika wiedza
HIP czas chwila
HIP runda okres
HIP awans trofeum
HIP podmiot człowiek
HIP podmiot osoba
HIP nurt metoda
HIP sugestia wpływ
HIP sprzęt kolekcja
HIP stacja siedziba
HIP fraza zbiór
HIP fantazja odwaga
HIP logika mądrość
HIP ubóstwo deficyt
HIP odbyt otwór
HIP wymowa treść
HIP woda pustka
HIP talia zestaw
HIP format miara
HIP epizod szczegół
HIP rozkwit ewolucja
HIP czat dyskurs
HIP tura okres
HIP egzamin runda
HIP zona obszar
HIP żniwo rezultat
HIP księga rozdział
HIP wrażenie reakcja
HIP dodatek dochód
HIP rzecznik doradca
HIP lada stół
HIP słabość minus
HIP kostium komplet
HIP grubość kaliber
HIP grubość miara
HIP pełnia stan
HIP kulka porcja
HIP ziomek swój
HIP wartość rozmiar
HIP przewaga waga
HIP astra opel
HIP klub frakcja
HIP patent zgoda
HIP płomień kolor
HIP adidas chory
HIP mówiący nadawca
HIP depozyt kapitał
HIP zarzut wymówka
HIP pobudka powód
HIP wygoda atut
HIP komfort atut
HIP wygoda plus
HIP oficyna firma
HIP oficyna wydawca
HIP wpływ zjawisko
HIP paść pułapka
HIP egzamin tura
HIP uprawa flora
HIP szatan złe
HIP post umiar
HIP bojkot walka
HIP gleba warstwa
HIP dzienny student
HIP bohater podmiot
HIP awans nagroda
HIP przybyły nowy
HIP korpus zbiór
HIP grzech zdrada
HIP gloria kółko
HIP mleko dawka
HIP żółty kolorowy
HIP znajomy swój
HIP targ sprzedaż
SYN runda stadium
ANT długo prędko
ANT dach podłoga
ANT cienki mocny
ANT laska pasztet
ANT objąć ustąpić
ANT swobodny zajęty
HIP przybyły obcy
HIP bonus trofeum
HIP kopa góra
HIP komfort plus
HIP nosek czubek
HIP nosek szczyt
HIP dziób twarz
HIP pysk dziób
HIP nuda stan
HIP ślad odrobina
HIP dylemat schemat
HIP depozyt fundusz
HIP soba makaron
HIP los przymus
HIP marina obraz
HIP przymus powód
HIP miał proszek
HIP zwierzę twór
HIP pokład warstwa
HIP mój ślubny
HIP komedia dramat
MN brać bracie
DLM brać braci
ZEN facet facetka
ZEN powód powódka
ZEN muzyk muzyczka
ZEN cygan cyganka
ZEN starszy starsza
SYN świt rano
SYN strefa zona
SYN sekcja resort
ANT stać płynąć
ANT chodzić jeździć
ANT kłaść stawiać
ANT zabierać kłaść
ANT jasno czarno
ANT czarno różowo
ANT czarno kolorowo
ANT szukać chować
ANT czysty fałszywy
ANT ciemny bystry
ANT zgubić uratować
ANT kot pies
ANT kot mysz
HIP radość humor
HIP smutek humor
HIP kolejka pociąg
HIP piękno urok
HIP piękno czar
HIP młoda kobieta
HIP wersja gatunek
HIP wersja typ
HIP wariant gatunek
HIP wada syndrom
HIP wada choroba
HIP wojewoda ciało
HIP hasło ideał
HIP legenda pogląd
HIP jogurt dawka
HIP idol przykład
HIP wymóg stan
HIP poddany obywatel
MN rano rana
MN zimno zimna
MN gmin gminy
MN miał miały
MN cześć czci
MN liście liścia
MN czuj czuje
MN wiedza wiedze
DLM cześć czci
DLM liście liść
DLM liście liści
DLM metro metr
DLM porto port
DLM obraza obraz
DLM zaraza zaraz
DLM center centrów
DLM susz suszy
DLM wiedza wiedz
DOK bronić zabronić
DOK wieść powieść
DOK stawiać stawić
DOK brać pobrać
DOK nieść znieść
DOK chować zachować
DOK robić narobić
DOK kryć pokryć
ANT jechać tkwić
ANT tkwić jeździć
"""
BR={tuple(l.split()) for l in BLOCK_REL.splitlines() if l.strip() and not l.startswith('#')}
BR|={(t,b,a) for t,a,b in BR if t in ('SYN','ANT')}
vocab=dict(V['vocab']); nice=set(V['nice'])
# ---- Słowosieć (plWordNet 4.5)
import re, morfeusz2 as _m
_A=_m.Morfeusz(generate=False)
OK=re.compile(r'^[a-ząćęłńóśźż]{3,8}$')
BADR=['kurw','chuj','huj','pierdol','jeba','jebi','pizd','cip','kutas','fiut','pedał','ciot','dziwk','szmat','zjeb','cwel','murzyn','gówn','sperm','penis','pochw','porno','dup']
Zf=lambda w: wordfreq.zipf_frequency(w,'pl')
_lc={}
def lemma_ok(w):
    if w not in _lc:
        good=False
        if OK.match(w) and not any(b in w for b in BADR):
            for a in _A.analyse(w):
                l,t,qs=a[2][1],a[2][2],a[2][3]
                if t!='ign' and l.split(':')[0]==w and not any(q.startswith(('nazw','imię','człon','pseud')) and q!='nazwa_pospolita' for q in qs): good=True
        _lc[w]=good
    return _lc[w]
def aspect(w):
    ts={a[2][2] for a in _A.analyse(w) if a[2][1].split(':')[0]==w}
    return 'perf' if 'inf:perf' in ts else ('imperf' if 'inf:imperf' in ts else None)
PW=json.load(open('plwn/plwn_rel.json'))
# Słowosieć links senses, players see words. Drop a pair when, for either word, the part of speech the pair needs is
# a minor use of that word in KWJP (brać = bractwo needs the noun "brać", but "brać" is a verb 99.8% of the time;
# zbyt -> sprzedaż needs the noun "zbyt", read as the adverb "too").
_POS=json.load(open('kwjp_pos.json'))
_C={**dict.fromkeys(['subst','depr'],'noun'),**dict.fromkeys(['adj','adja','adjp','adjc'],'adj'),'adv':'adv',
    **dict.fromkeys(['fin','praet','inf','ger','pact','ppas','pcon','pant','impt','imps','bedzie','winien'],'verb')}
def _mpos(w): return {_C.get(a[2][2].split(':')[0]) for a in _A.analyse(w) if a[2][1].split(':')[0]==w}-{None}
def _share(w,pos): d=_POS.get(w); return d.get(pos,0)/sum(d.values()) if d else 1.0
def pos_ok(a,b):
    common=_mpos(a)&_mpos(b)
    return not common or max(min(_share(a,x),_share(b,x)) for x in common)>=0.2
POS_DROPPED=[]
# HIP targets too general for a player to guess (zero -> ilość, rok -> pora, żart -> uczynek, dialog -> czynność)
HIP_GENERAL={'ogół','ilość','czyn','uczynek','czynność','cecha','obręb','pora','fakt','przebieg','sposób'}
POS_KEEP={('lewo','prawo'),('prawo','lewo')}  # "prawo" is mostly the law, but next to "lewo" it is a direction
TH={'ZDR':(2.5,1.8),'ZEN':(2.5,1.8),'MLO':(2.0,1.5),'STW':(2.5,1.8),'ANT':(2.8,2.5),'ASP':(2.8,2.3),'SYN':(3.0,3.0),'HIP':(3.0,3.0)}
PW.pop('MLO',None); PW.pop('STW',None)
for t,ps in PW.items():
    src_min,dst_min=TH[t]; keep=set()
    for a,b in ps:
        if a==b or not (lemma_ok(a) and lemma_ok(b)) or Zf(a)<src_min or Zf(b)<dst_min: continue
        if t=='ANT' and (a=='nie'+b or b=='nie'+a): continue
        if t in ('SYN','ANT','HIP'):
            if a not in nice or b not in nice: continue
            if (a,b)not in POS_KEEP and not pos_ok(a,b): POS_DROPPED.append((t,a,b)); continue
            if t=='HIP' and b in HIP_GENERAL: continue
            if len(a)==len(b) and sum(x!=y for x,y in zip(a,b))<=1: continue
            def lev(x,y):
                d=list(range(len(y)+1))
                for i,cx in enumerate(x,1):
                    pr,d[0]=d[0],i
                    for j,cy in enumerate(y,1): pr,d[j]=d[j],min(d[j]+1,d[j-1]+1,pr+(cx!=cy))
                return d[-1]
            if lev(a,b)<=2: continue
            p=0
            while p<min(len(a),len(b)) and a[p]==b[p]: p+=1
            if p>=4: continue
        if t=='ASP':
            if aspect(a)=='imperf' and aspect(b)=='perf': keep.add(('DOK',a,b))
            continue
        keep.add((t,a,b))
    for tt,a,b in keep: rel.setdefault(tt,[]); rel[tt].append([a,b])
# comparatives from Morfeusz
_G=_m.Morfeusz(analyse=False); rel['STW']=[]
for w in sorted(nice):
    if Zf(w)<3.0 or not any(a[2][2].startswith('adj:sg:nom') and a[2][2].endswith(':pos') and a[2][1].split(':')[0]==w for a in _A.analyse(w)): continue
    try: gs=_G.generate(w)
    except Exception: continue
    for g in gs:
        if g[2].startswith('adj:sg:nom') and g[2].endswith(':com') and 'm1' in g[2] and OK.match(g[0]) and Zf(g[0])>=2.0: rel['STW'].append([w,g[0]])
for t in rel: rel[t]=sorted({tuple(p) for p in rel[t]})
rel['ZDR']=[p for p in rel['ZDR'] if p not in B]  # after plWN merge, so BLOCK covers Słowosieć pairs too
for t in rel: rel[t]=[p for p in rel[t] if (t,*p) not in BR]
# MN/DLM of words that are rarely nouns (jak -> jaki, lewo -> lewa, gorąco -> gorąca) and gen. pl. forms that read as an
# infinitive (bycie -> być, życie -> żyć, poczucie -> poczuć): a player never thinks of them
for t in ('MN','DLM'): rel[t]=[(a,b) for a,b in rel[t] if _share(a,'noun')>=0.2 and not (t=='DLM' and 'verb' in _mpos(b))]
# ZEN must link two lexemes, not two forms of one: drop adjective gender pairs (mały -> mała, kary -> kara) and
# pairs whose "female" word is a form of the first that is barely a lemma in KWJP (potwór -> potwora = gen.),
# but keep kochanek -> kochanka, wnuczek -> wnuczka (a real lemma that is also the genitive)
_KW=json.load(open('kwjp_lemma.json'))
def _lemmas(w): return {a[2][1].split(':')[0] for a in _A.analyse(w)}
def _is_adj(w): return any(a[2][1].split(':')[0]==w and a[2][2].startswith('adj') for a in _A.analyse(w))
rel['ZEN']=[p for p in rel['ZEN'] if not (_is_adj(p[0]) or (p[0] in _lemmas(p[1]) and _KW.get(p[1],0)<0.3))]
print('dropped for part of speech',len(POS_DROPPED),sorted(POS_DROPPED))
print('after plWN',{k:len(v) for k,v in rel.items()})
import random; random.seed(3)
for k in ('STW','SYN','HIP'): print(k, random.sample(rel[k],min(18,len(rel[k]))))
for k,ps in rel.items():
    for a,b in ps:
        for w in (a,b):
            if w not in vocab: vocab[w]=wordfreq.zipf_frequency(w,'pl')
words=sorted(vocab,key=lambda w:-vocab[w]); idx={w:i for i,w in enumerate(words)}
relw={w for ps in rel.values() for p in ps for w in p}
flags=''.join('2' if w in nice else ('1' if w in relw else '0') for w in words)
import morfeusz2
A=morfeusz2.Morfeusz(generate=False); lid={}; lem=[]
for w in words:
    ls=sorted({a[2][1].split(':')[0] for a in A.analyse(w) if a[2][2]!='ign'} or {w})
    l=w if w in ls else ls[0]
    lem.append(lid.setdefault(l,len(lid)))
out={'v':1,'words':'\n'.join(words),'nice':flags,'lem':','.join(format(x,'x') for x in lem),'rel':{k:[x for a,b in ps for x in (idx[a],idx[b])] for k,ps in rel.items()}}
s=json.dumps(out,ensure_ascii=False,separators=(',',':'))
open('../web/splot-data.json','w').write(s)
print(len(words), flags.count('1'), {k:len(v) for k,v in rel.items()}, len(s.encode())//1024,'KB')
