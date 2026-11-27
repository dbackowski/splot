import json, wordfreq
rel=json.load(open('rel.json')); V=json.load(open('vocab.json'))
BLOCK="""ara arka,autor autorek,baja bajeczka,baja bajka,beka beczka,bela belka,boja bójka,bor borek,brat bratek,budyń budynek,but butik,cyc cycek,czop czopek,człon członek,dar darek,dupa dupka,dusz duszek,gnój gnojek,gra gruszka,graf grafik,grosz groszek,guz guzik,gęba gąbka,hala halka,jar jarek,kanon kanonik,katol katolik,kita kitka,klata klatka,kler kleryk,klin klinik,kod kodek,kola kolka,komora komórka,kora korka,kota kotka,kur kurek,kuzyna kuzynka,kół kołek,lin linek,maca macka,mag magik,maja majka,mara marka,masa maseczka,masa maska,mata matka,mazur mazurek,meta metka,mnich mniszek,mrok mroczek,męka mączka,nauka nauczka,obrzęd obrządek,odłam odłamek,pac paczek,paka paczka,pal paluszek,pan panek,papa papka,para parka,pała pałka,pała pałeczka,pięta piątka,piła piłka,piła piłeczka,pion pionek,płacz płaczek,płata płatka,proba próbka,próba próbka,prom promyk,przód przodek,pudel pudelek,pęk pączek,robota robótka,rola rolka,róż rożek,seta setka,siła siłka,sit sitek,skok skoczek,spis spisek,sprawa sprawka,spód spodek,stan stanik,sznura sznurka,szopa szopka,sztuka sztuczka,szyba szybka,szyna szynka,sąsiad sąsiadek,takt taktyk,tara tarka,tlen tlenek,ton tonik,tur turek,tyka tyczka,tłum tłumik,ustawa ustawka,waga ważka,wiece wieczko,wierch wierszyk,wróg wróżek,wymowa wymówka,wypad wypadek,wyrzut wyrzutek,występ występek,wóda wódka,wójt wojtek,zad zadek,zastawa zastawka,łat łatek,łup łupek,ziom ziomek,tył tyłek,tył tyłeczek,tyłek tyłeczek,dziad dziadek,czara czarka,potrawa potrawka,poprawa poprawka,wyprawa wyprawka,zabawa zabawka,wnuka wnuczka,dąbrowa dąbrówka,klata klatka,księga książka,morda mordka,wór woreczek,wór worek,kawał kawałek,karta kartka,robak robaczek"""
B={tuple(p.split()) for p in BLOCK.split(',')}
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
TH={'ZDR':(2.5,1.8),'ZEN':(2.5,1.8),'MLO':(2.0,1.5),'STW':(2.5,1.8),'ANT':(2.8,2.5),'ASP':(2.8,2.3),'SYN':(3.0,3.0),'HIP':(3.0,3.0)}
PW.pop('MLO',None); PW.pop('STW',None)
for t,ps in PW.items():
    src_min,dst_min=TH[t]; keep=set()
    for a,b in ps:
        if a==b or not (lemma_ok(a) and lemma_ok(b)) or Zf(a)<src_min or Zf(b)<dst_min: continue
        if t=='ANT' and (a=='nie'+b or b=='nie'+a): continue
        if t in ('SYN','ANT','HIP'):
            if a not in nice or b not in nice: continue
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
# ZEN must link two lexemes, not two forms of one: drop adjective gender pairs (mały -> mała, kary -> kara) and
# pairs whose "female" word is a form of the first that is barely a lemma in KWJP (potwór -> potwora = gen.),
# but keep kochanek -> kochanka, wnuczek -> wnuczka (a real lemma that is also the genitive)
_KW=json.load(open('kwjp_lemma.json'))
def _lemmas(w): return {a[2][1].split(':')[0] for a in _A.analyse(w)}
def _is_adj(w): return any(a[2][1].split(':')[0]==w and a[2][2].startswith('adj') for a in _A.analyse(w))
rel['ZEN']=[p for p in rel['ZEN'] if not (_is_adj(p[0]) or (p[0] in _lemmas(p[1]) and _KW.get(p[1],0)<0.3))]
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
