// Regression checks for splot-data.json: known-bad words/pairs must stay out, known-good ones must stay in.
// Run: node web/test_data.js   (after data_build/export.py). When fixing a data bug, add its case to BAD.
// Entries: "word <w>" = w is in the dictionary at all; "nice <w>" = w is a good base form (nice=2);
// "<TYPE> <a> <b>" = relation pair a -> b.
const d = JSON.parse(require('fs').readFileSync(__dirname + '/splot-data.json', 'utf8'));

const BAD = [
  'nice posta', 'MN posta posty', 'DLM posta post',   // "posta" is really gen. of "post", not a lemma (2-bvg6te)
  'nice kota', 'nice gościa', 'nice wiersza', 'nice bracia',   // same homograph rule (build.py HOMO)
  'word star', 'word cover', 'word for', 'word ford', 'nice dna', 'nice prze', 'nice tudzież', 'nice cool', 'ZEN mały mała', 'ZEN kary kara', 'ZEN potwór potwora',   // BAD_WORDS, ZEN form filter
  'nice warszawa', 'nice marek', 'nice nowa', 'nice duda', 'nice king',   // KWJP corpus check: names, adj. forms, English
  'word mona',   // a name, not a word players know (2-readme: żona ≈ mona); build.py BAD_WORDS
  'ZDR woda wódka', 'ZDR piła piłka', 'ZDR karta kartka', 'ZDR sprawa sprawka', 'ZDR dom domina', 'ZDR król królik', 'ZDR baran kożuch', 'ZDR litr literek', 'ZDR sieć siatka', 'ZDR kanapa kanapka',  // export.py BLOCK
  'SYN brać bractwo', 'HIP zbyt sprzedaż', 'HIP mały chłopak', 'HIP dzisiaj doba',   // export.py part-of-speech filter
  'HIP zero ilość', 'HIP rok pora', 'HIP żart uczynek', 'HIP waga cecha',   // export.py HIP_GENERAL
  'DOK tworzyć otworzyć', 'DOK móc pomóc', 'DOK stać dostać', 'DOK pisać podpisać',   // build.py: no more "prefix + verb" rule
  'MN jak jaki', 'MN lewo lewa', 'DLM życie żyć', 'DLM bycie być',   // export.py: MN/DLM noun share and infinitive filter
];
// every hand-reviewed bad pair in export.py BLOCK_REL ("TYPE a b"; SYN/ANT both ways) must stay out too
const blockRel = (require('fs').readFileSync(__dirname + '/../data_build/export.py', 'utf8').match(/BLOCK_REL="""([^]*?)"""/) || [, ''])[1]
  .split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#'));
for (const l of blockRel) { const [t, a, b] = l.split(' '); BAD.push(l); if (t === 'SYN' || t === 'ANT') BAD.push(`${t} ${b} ${a}`); }
const GOOD = [
  'word żona', 'nice post', 'nice kot', 'nice matka', 'nice pisać',
  'MN post posty', 'DLM post postów', 'MN kot koty', 'DLM matka matek',
  'ZDR kot kotek', 'ZEN kot kotka', 'ZEN król królowa', 'ZEN aktor aktorka', 'ZEN brat siostra', 'ZEN kochanek kochanka', 'ZEN wnuczek wnuczka', 'DOK pisać napisać', 'DOK czuć poczuć', 'DOK robić zrobić', 'DOK kochać pokochać', 'MN życie życia', 'DLM zmiana zmian',
  // real lemmas that look like forms of other words; must survive the automatic filters (build.py KEEP)
  'nice muzyk', 'nice polityk', 'nice danie', 'nice białko', 'nice bór', 'nice młode', 'HIP bór las', 'SYN ojciec tato',
  'nice łódź', 'nice żółtek', 'nice przed', 'nice oraz', 'nice port', 'nice spot', 'nice rock', 'MN dno dna', 'nice mania', 'nice toyota', 'nice but',
  'ANT lewo prawo', 'HIP młode zwierzę', 'SYN autor twórca', 'ANT dzień noc', 'HIP dom budynek', 'HIP lato sezon',   // good SYN/ANT/HIP the filters must keep   // survive the KWJP check (KEEP / lowercase use)
];

const words = d.words.split('\n'), idx = new Map(words.map((w, i) => [w, i]));
const pairs = {};
for (const [t, r] of Object.entries(d.rel)) { pairs[t] = new Set(); for (let i = 0; i < r.length; i += 2) pairs[t].add(r[i] + ',' + r[i + 1]); }
const has = s => {
  const [t, a, b] = s.split(' ');
  if (t === 'word') return idx.has(a);
  if (t === 'nice') return idx.has(a) && d.nice[idx.get(a)] === '2';
  return idx.has(a) && idx.has(b) && !!pairs[t] && pairs[t].has(idx.get(a) + ',' + idx.get(b));
};
const fails = [...BAD.filter(has).map(s => 'present but should not be: ' + s),
               ...GOOD.filter(s => !has(s)).map(s => 'missing: ' + s)];
fails.forEach(f => console.log('FAIL', f));
console.log(fails.length ? `${fails.length} failure(s)` : `ok (${BAD.length} bad, ${GOOD.length} good)`);
process.exit(fails.length ? 1 : 0);
