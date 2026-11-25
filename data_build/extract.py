import csv, json, collections
lu={}
for r in csv.reader(open('plwn/lexicalunit.tsv'),delimiter='\t'):
    if r[3] in ('1','2','3','4'): lu[r[0]]=(r[1],r[3],r[8])
out=collections.defaultdict(set)
# lexical relations: (rel id) -> (type, swap?) ; swap means base=child
LEX={'56':('ZDR',1),'53':('ZEN',1),'55':('MLO',1),'151':('STW',1),'104':('ANT',0),'101':('ANT',0),'3425':('ASP',0)}
for p,c,t,*_ in csv.reader(open('plwn/lexicalrelation.tsv'),delimiter='\t'):
    if t not in LEX or p not in lu or c not in lu: continue
    typ,sw=LEX[t]; a,b=lu[p][0],lu[c][0]
    if a==b: continue
    out[typ].add((b,a) if sw else (a,b))
s2u=collections.defaultdict(list)
for u,s,_ in csv.reader(open('plwn/unitandsynset.tsv'),delimiter='\t'):
    if u in lu: s2u[s].append(lu[u])
for s,us in s2u.items():
    names=sorted({u[0] for u in us if u[1] in ('1','2','4') and u[2]=='1'})
    if 2<=len(names)<=8:
        for a in names:
            for b in names:
                if a!=b: out['SYN'].add((a,b))
for p,c,t,*_ in csv.reader(open('plwn/synsetrelation.tsv'),delimiter='\t'):
    if t!='11': continue
    hyper={u[0] for u in s2u.get(p,[]) if u[1]=='2' and u[2]=='1'}; hypo={u[0] for u in s2u.get(c,[]) if u[1]=='2' and u[2]=='1'}
    for a in hypo:
        for b in hyper:
            if a!=b: out['HIP'].add((a,b))
json.dump({k:sorted(v) for k,v in out.items()},open('plwn/plwn_rel.json','w'),ensure_ascii=False)
print({k:len(v) for k,v in out.items()})
