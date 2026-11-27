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
  'ZDR woda wódka', 'ZDR piła piłka', 'ZDR karta kartka', 'ZDR sprawa sprawka',  // export.py BLOCK
];
const GOOD = [
  'word żona', 'nice post', 'nice kot', 'nice matka', 'nice pisać',
  'MN post posty', 'DLM post postów', 'MN kot koty', 'DLM matka matek',
  'ZDR kot kotek', 'ZEN kot kotka', 'ZEN król królowa', 'ZEN aktor aktorka', 'ZEN brat siostra', 'ZEN kochanek kochanka', 'ZEN wnuczek wnuczka', 'DOK pisać napisać',
  // real lemmas that look like forms of other words; must survive the automatic filters (build.py KEEP)
  'nice muzyk', 'nice polityk', 'nice danie', 'nice białko', 'nice bór', 'nice młode', 'HIP bór las', 'SYN ojciec tato',
  'nice łódź', 'nice żółtek', 'nice przed', 'nice oraz', 'nice port', 'nice spot', 'nice rock', 'MN dno dna', 'nice mania', 'nice toyota', 'nice but',   // survive the KWJP check (KEEP / lowercase use)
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
