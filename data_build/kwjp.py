"""Lemma frequencies from KWJP (Korpus Współczesnego Języka Polskiego, IPI PAN), CC BY 4.0:
https://github.com/ipipan/kwjp100-varia  ->  kwjp_lemma.json {lemma: ipm}, used by build.py.

Unlike wordfreq (lowercased surface strings) these are per lemma and case-sensitive, so they tell a real word
from a form of another word ("posta" is mostly gen. of "post") or from a name ("Mona", "Warszawa").
Run once from data_build/: python kwjp.py  (downloads ~3 MB)."""
import csv, gzip, io, json, re, urllib.request, collections
URL = 'https://raw.githubusercontent.com/ipipan/kwjp100-varia/main/freqlists/kwjp100-slowa-lemma-all.csv.gz'
SKIP = {'xxx', 'xxs', 'brev', 'interp', 'dig', 'romandig', 'frag', 'interj'}  # foreign, abbreviations, noise
WORD = re.compile(r'^[a-ząćęłńóśźżA-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]{2,7}$')       # lowercase or Capitalized, like build.OK

raw = urllib.request.urlopen(URL).read()
ipm = collections.Counter()
for r in csv.reader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)), encoding='utf-8')):
    if len(r) < 4 or r[1] in SKIP or not WORD.match(r[0]): continue
    ipm[r[0]] += float(r[3])  # sum over grammatical classes (fin, praet, inf, … of one verb)
json.dump({w: round(v, 2) for w, v in sorted(ipm.items()) if v >= 0.05}, open('kwjp_lemma.json', 'w'),
          ensure_ascii=False, separators=(',', ':'))
print('lemmas', len(ipm))
