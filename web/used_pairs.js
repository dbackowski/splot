// Lexical pairs that puzzles actually use, most frequent first, for manual review of data quality.
// Run: node web/used_pairs.js [TYPE ...]   Bad pairs go to data_build/export.py BLOCK_REL (or BLOCK for ZDR).
const W = require('./engine.js'), fs = require('fs');
const X = W.buildIndex(JSON.parse(fs.readFileSync(__dirname + '/splot-data.json', 'utf8')));
const only = process.argv.slice(2), count = {};
for (const lv of [1, 2, 3]) for (let s = 0; s < 500; s++) {
  const P = W.generate(X, 'u' + s, lv); if (!P) continue;
  for (const e of P.edges) if (W.TYPES[e.t].lex && (!only.length || only.includes(e.t))) {
    const k = `${e.t} ${P.solution[e.a]} ${P.solution[e.b]}`; count[k] = (count[k] || 0) + 1;
  }
}
const byType = {};
for (const [k, n] of Object.entries(count).sort((a, b) => b[1] - a[1])) (byType[k.split(' ')[0]] ||= []).push(k.slice(k.indexOf(' ') + 1).replace(' ', '>') + (n > 1 ? '×' + n : ''));
for (const t in byType) console.log(`${t} (${byType[t].length}): ${byType[t].join(', ')}\n`);
