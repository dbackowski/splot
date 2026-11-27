// Regression checks for splot-data.json: known-bad words/pairs must stay out, known-good ones must stay in.
// Run: node web/test_data.js   (after data_build/export.py). When fixing a data bug, add its case to BAD.
// Entries: "nice <word>" = word is a good base form (nice=2); "<TYPE> <a> <b>" = relation pair a -> b.
const d = JSON.parse(require('fs').readFileSync(__dirname + '/splot-data.json', 'utf8'));

const BAD = [
  'nice posta', 'MN posta posty', 'DLM posta post',   // "posta" is really gen. of "post", not a lemma (2-bvg6te)
  'nice kota', 'nice gościa', 'nice wiersza', 'nice bracia',   // same homograph rule (build.py HOMO)
  'ZDR woda wódka', 'ZDR piła piłka', 'ZDR karta kartka', 'ZDR sprawa sprawka',  // export.py BLOCK
];
const GOOD = [
  'nice post', 'nice kot', 'nice matka', 'nice pisać',
  'MN post posty', 'DLM post postów', 'MN kot koty', 'DLM matka matek',
  'ZDR kot kotek', 'ZEN kot kotka', 'DOK pisać napisać',
  // real lemmas that look like forms of other words; must survive the homograph rule (build.py HOMO_KEEP)
  'nice muzyk', 'nice polityk', 'nice danie', 'nice białko', 'nice bór', 'nice młode', 'HIP bór las', 'SYN ojciec tato',
];

const words = d.words.split('\n'), idx = new Map(words.map((w, i) => [w, i]));
const pairs = {};
for (const [t, r] of Object.entries(d.rel)) { pairs[t] = new Set(); for (let i = 0; i < r.length; i += 2) pairs[t].add(r[i] + ',' + r[i + 1]); }
const has = s => {
  const [t, a, b] = s.split(' ');
  if (t === 'nice') return idx.has(a) && d.nice[idx.get(a)] === '2';
  return idx.has(a) && idx.has(b) && !!pairs[t] && pairs[t].has(idx.get(a) + ',' + idx.get(b));
};
const fails = [...BAD.filter(has).map(s => 'present but should not be: ' + s),
               ...GOOD.filter(s => !has(s)).map(s => 'missing: ' + s)];
fails.forEach(f => console.log('FAIL', f));
console.log(fails.length ? `${fails.length} failure(s)` : `ok (${BAD.length} bad, ${GOOD.length} good)`);
process.exit(fails.length ? 1 : 0);
