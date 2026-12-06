import morfeusz2, wordfreq, re, json, random, collections
A=morfeusz2.Morfeusz(generate=False); G=morfeusz2.Morfeusz(analyse=False)
OK=re.compile(r'^[a-ząćęłńóśźż]{3,8}$')
Z=lambda w: wordfreq.zipf_frequency(w,'pl')
BAD_ROOTS=['kurw','chuj','huj','pierdol','jeba','jebi','pizd','cip','kutas','fiut','pedał','pedal','ciot','dziwk','szmat','zjeb','spierd','wypierd','dupk','sra','gówn','gown','cwel','murzyn','żyd','cygan','ruch','debil','idiot','kretyn','pojeb','sperm','penis','pochw','seks','porno','nazist','hitler','zabij','trup','gwałc','gwałt','samobój']
# words removed from the dictionary entirely: the common-noun reading exists in SGJP, but the frequency
# comes from a name or another sense players won't think of
BAD_WORDS={'mona',   # koczkodan mona; frequency is the name Mona
           'star','cover',  # English ("cover" = cover version, "Star" trucks), gave star -> stary, cover -> kawałek
           'for','ford',  # English / brand (review of the 300 most frequent puzzle words)
           'dna'}  # reads as DNA; stays reachable as plural of dno (MN dno -> dna), just never a base form
def clean(w): return not any(w.startswith(b) or b in w for b in BAD_ROOTS[:12]) and not any(w.startswith(b) for b in BAD_ROOTS)
def ana(w):
    out=[]
    for a in A.analyse(w):
        lem,tag,qs=a[2][1],a[2][2],a[2][3]
        if tag=='ign' or lem[:1].isupper(): continue
        if any(q!='nazwa_pospolita' and q.startswith(('nazw','imię','człon','pseud','tytuł','marka','przyd','patron')) for q in qs): continue
        out.append((lem.split(':')[0],tag))
    return out
def gen(lem):
    try: return [(g[0],g[2]) for g in G.generate(lem)]
    except Exception: return []
def noun_lemma(w):
    """genders if w is a base-form common noun"""
    gs=set()
    for lem,tag in ana(w):
        p=tag.split(':')
        if p[0]=='subst' and lem==w and p[1]=='sg' and 'nom' in p[2].split('.'): gs.update(p[3].split('.'))
    return gs
# ---- vocabulary
top=[w for w in wordfreq.top_n_list('pl',200000) if OK.match(w) and clean(w) and w not in BAD_WORDS]
vocab={}  # word -> zipf
nice=set()
for w in top:
    z=Z(w)
    if z<2.5: continue
    an=ana(w)
    if not an: continue
    vocab[w]=z
    for lem,tag in an:
        p=tag.split(':')
        if lem!=w: continue
        if p[0]=='subst' and p[1]=='sg' and 'nom' in p[2]: nice.add(w)
        elif p[0]=='inf': nice.add(w)
        elif p[0]=='adj' and p[1]=='sg' and 'nom' in p[2] and 'm1' in p[3] and p[-1]=='pos': nice.add(w)
        elif p[0] in ('adv','prep','conj','qub') and len(w)>=4: nice.add(w)
print('vocab',len(vocab),'nice',len(nice))
rel=collections.defaultdict(set)
def evidence(w):
    return len({f for f,t in gen(w) if f!=w and Z(f)>=1.5})
isadj=lambda w: any(t.startswith('adj') for l,t in ana(w))
Q=set()
for w in nice:
    an=[t.split(':')[0] for l,t in ana(w) if l==w]
    if any(p in ('adv','prep','conj','qub') for p in an): 
        if vocab[w]>=3.3: Q.add(w)
    elif evidence(w)>=3: Q.add(w)
print('quality nice',len(Q))
# Homographs: a rare lemma that is mostly an inflected form of a more frequent noun ("posta" = gen. of "post",
# "kota" = gen. of "kot"). Its frequency belongs to the other word, and none of its own frequent forms
# are unambiguous. Without this, puzzles get chains like post -> posta -> posty.
# real words that the automatic filters below (homographs, KWJP corpus check) would drop
KEEP={'danie','białko','starcie','żarcie','weto','runo','jaskier','mol','bór','młode','tato',
      'mania','dudek','sikora','drozd','kalina','łódź','żółtek','fretka'}
def own_forms(w): return {f for f,t in gen(w) if f!=w and Z(f)>=1.5 and {l for l,_ in ana(f)}=={w}}
def shadowed(w): return any(l!=w and t.startswith('subst') and Z(l)>Z(w) for l,t in ana(w))
homo={w for w in Q if w not in KEEP and shadowed(w) and not own_forms(w)
      and not any(t.split(':')[0] in ('adv','prep','conj','qub') for l,t in ana(w) if l==w)}
print('homographs dropped',len(homo))
# Corpus check with KWJP lemma frequencies (kwjp.py): a good base form must be a lemma players actually meet.
# Drops feminine/neuter adjective forms (nowa, piękne), surnames and places (duda, lublin), English (king, got),
# rare homographs, and names that are mostly written capitalized (Mona, Marek, Warszawa vs mona, marek, warszawa).
KW=json.load(open('kwjp_lemma.json'))
# Function words and adverbs need more: rare ones are archaic, slang or English (prze, gwoli, tudzież; git, cool, offline).
def min_ipm(w):
    cls={t.split(':')[0] for l,t in ana(w) if l==w}
    return 5 if cls&{'prep','conj','comp','qub'} else 1 if 'adv' in cls else 0.3
def corpus_ok(w): return KW.get(w,0)>=min_ipm(w) and KW.get(w[0].upper()+w[1:],0)<=3*KW.get(w,0)
rare={w for w in Q-homo if w not in KEEP and not corpus_ok(w)}
print('corpus check dropped',len(rare))
nice=Q-homo-rare
nouns={w:noun_lemma(w) for w in nice if not isadj(w)}; nouns={w:g for w,g in nouns.items() if g}
# DLM / MN
for w,gs in nouns.items():
    if vocab[w]<3.0: continue
    for f,tag in gen(w):
        p=tag.split(':')
        if p[0]!='subst' or not OK.match(f) or f==w or not clean(f) or Z(f)<1.0: continue
        if p[1]=='pl' and 'gen' in p[2].split('.'): rel['DLM'].add((w,f))
        if p[1]=='pl' and 'nom' in p[2].split('.'): rel['MN'].add((w,f))
# ZDR candidates
def alts(s):
    out={s}
    for a,b in (('o','ó'),('ę','ą'),('ó','o'),('ie','')):
        i=s.rfind(a)
        if i>=0: out.add(s[:i]+b+s[i+len(a):])
    return out
PAL={'k':'cz','g':'ż','ch':'sz','c':'cz','r':'r','ń':'n','ś':'s','ź':'z','ć':'c'}
def stems(s):
    out={s}
    for a,b in PAL.items():
        if s.endswith(a): out.add(s[:-len(a)]+b)
    return out
def zdr_cands(w,gs):
    c=set()
    if gs & {'m1','m2','m3'} and not w.endswith(('a','o','e')):
        for s in stems(w):
            for st in alts(s):
                for suf in ('ek','ik','yk','eczek','uszek'): c.add(st+suf)
    if 'f' in gs and w.endswith('a'):
        for s in stems(w[:-1]):
            for st in alts(s):
                for suf in ('ka','eczka','uszka','iczka','yczka'): c.add(st+suf)
    if 'n' in gs and w.endswith(('o','e')):
        for s in stems(w[:-1]):
            for st in alts(s):
                for suf in ('ko','eczko','uszko','ątko'): c.add(st+suf)
    return c
ZDR_BLOCK={('woda','wódka'),('list','listek'),('mama','mamka'),('kot','kotek'),('bok','boczek')}
ZDR_BLOCK.discard(('kot','kotek'))
for w,gs in nouns.items():
    for c in zdr_cands(w,gs):
        if c==w or not OK.match(c) or (w,c) in ZDR_BLOCK: continue
        cg=noun_lemma(c)
        if not cg or Z(c)<2.2 or evidence(c)<3: continue
        gm=lambda g: 'm' if g[0]=='m' else g
        if {gm(x) for x in gs} & {gm(x) for x in cg}: rel['ZDR'].add((w,c))
# ZEN curated + rule for m1 -ka/-rka/-niczka
CUR="byk krowa,kogut kura,koń klacz,ogier klacz,baran owca,kot kotka,lis lisica,lew lwica,wilk wilczyca,tygrys tygrysica,osioł oślica,niedźwiedź niedźwiedzica,jeleń łania,kaczor kaczka,indyk indyczka,słoń słonica,ojciec matka,tata mama,brat siostra,syn córka,dziadek babcia,wujek ciocia,król królowa,książę księżna,pan pani,chłopak dziewczyna,chłopiec dziewczynka,mąż żona,teść teściowa,szef szefowa,cesarz cesarzowa,bóg bogini,mistrz mistrzyni,sąsiad sąsiadka,aktor aktorka,lekarz lekarka,pisarz pisarka,malarz malarka,kucharz kucharka,student studentka,uczeń uczennica,nauczyciel nauczycielka,sportowiec sportsmenka,pilot pilotka,sprzedawca sprzedawczyni,urzędnik urzędniczka,pracownik pracownica,dyrektor dyrektorka,kierowca kierowczyni,przyjaciel przyjaciółka,kolega koleżanka,narzeczony narzeczona,wnuk wnuczka,bratanek bratanica,siostrzeniec siostrzenica,pasierb pasierbica,kuzyn kuzynka,gospodarz gospodyni,anioł anielica,czarodziej czarodziejka,poeta poetka,artysta artystka,turysta turystka,dentysta dentystka,piosenkarz piosenkarka,tancerz tancerka,śpiewak śpiewaczka,sędzia sędzina,więzień więźniarka,złodziej złodziejka,bohater bohaterka,kelner kelnerka,fryzjer fryzjerka,policjant policjantka,żołnierz żołnierka,mieszkaniec mieszkanka,cudzoziemiec cudzoziemka,wróg wróg,gość gość"
for pr in CUR.split(','):
    a,b=pr.split()
    if a!=b and OK.match(a) and OK.match(b) and Z(a)>=2 and Z(b)>=2: rel['ZEN'].add((a,b))
# DOK: pure aspect pairs come from Słowosieć (export.py, ASP). A "prefix + verb" rule here gave ~400 pairs that change
# the meaning (pisać -> podpisać, stać -> dostać, móc -> pomóc), so only these curated pairs missing from ASP are added.
DOK_CUR="czuć poczuć,cieszyć ucieszyć,karać ukarać,kochać pokochać,całować pocałować,ufać zaufać,wierzyć uwierzyć,wątpić zwątpić,podobać spodobać,starać postarać,modlić pomodlić,kłamać skłamać,leczyć wyleczyć,budzić obudzić,łamać złamać,myć umyć,pić wypić,płacić zapłacić,pytać zapytać,czekać poczekać,jechać pojechać,liczyć policzyć,chwalić pochwalić,dzielić podzielić,łączyć połączyć,palić spalić,tracić stracić,kraść ukraść,rosnąć urosnąć,piec upiec"
for pr in DOK_CUR.split(','):
    w,c=pr.split()
    if OK.match(c) and any(l==c and t=='inf:perf' for l,t in ana(c)) and Z(c)>=2.3: rel['DOK'].add((w,c))
for k,v in rel.items(): print(k,len(v))
print(sorted(rel['ZDR']))
json.dump({k:sorted(v) for k,v in rel.items()},open('rel.json','w'),ensure_ascii=False)
json.dump({'vocab':vocab,'nice':sorted(nice)},open('vocab.json','w'),ensure_ascii=False)
