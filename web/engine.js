/* Splot engine: word index, relations, puzzle generator and solver. Works in browser (global Splot) and Node. */
(function (root) {
  const TYPES = {
    ANA: { full: 'anagram', short: 'anagr.', dir: 0, lex: 0, w: 3 },
    WSP: { full: 'wspak', short: 'wspak', dir: 0, lex: 0, w: 4 },
    ADD: { full: '+1 litera', short: '+1 lit.', dir: 1, lex: 0, w: 2 },
    SWP: { full: '≈1 litera', short: '≈1 lit.', dir: 0, lex: 0, w: 2 },
    RYM: { full: 'rym', short: 'rym', dir: 0, lex: 0, w: 0.7 },
    ZAW: { full: 'ukryte w', short: 'ukr.', dir: 1, lex: 0, w: 0.7 },
    ZDR: { full: 'zdrobnienie', short: 'zdrob.', dir: 1, lex: 1, w: 4, der: 1 },
    MN:  { full: 'l. mnoga', short: 'l.mn.', dir: 1, lex: 1, w: 2 },
    DLM: { full: 'D. lm.', short: 'D.lm.', dir: 1, lex: 1, w: 3 },
    ZEN: { full: 'odp. żeński', short: 'żeń.', dir: 1, lex: 1, w: 5, der: 1 },
    DOK: { full: 'dokonany', short: 'dok.', dir: 1, lex: 1, w: 3 },
    SYN: { full: 'synonim', short: 'syn.', dir: 0, lex: 1, w: 4 },
    ANT: { full: 'antonim', short: 'ant.', dir: 0, lex: 1, w: 5 },
    HIP: { full: 'rodzaj', short: 'rodz.', dir: 1, lex: 1, w: 3 },
    STW: { full: 'st. wyższy', short: 'st.w.', dir: 1, lex: 1, w: 4, der: 1 },
  };

  function push(m, k, v) { const a = m.get(k); if (a) a.push(v); else m.set(k, [v]); }
  const sortS = s => s.split('').sort().join('');
  const rev = s => s.split('').reverse().join('');

  function buildIndex(data) {
    const words = data.words.split('\n');
    const id = new Map(words.map((w, i) => [w, i]));
    const nice = data.nice;
    const lem = data.lem.split(',').map(x => parseInt(x, 16));
    const ana = new Map(), pat = new Map(), del = new Map(), suf = new Map(), sub = new Map();
    for (let i = 0; i < words.length; i++) {
      const w = words[i];
      push(ana, sortS(w), i);
      for (let k = 0; k < w.length; k++) {
        push(pat, w.slice(0, k) + '_' + w.slice(k + 1), i);
        const d = w.slice(0, k) + w.slice(k + 1);
        if (k === 0 || w[k] !== w[k - 1]) push(del, d, i);
      }
      push(suf, w.slice(-3), i);
      // every word: any dictionary word is a valid answer, so the solver must see all containing words (matches holds())
      const seen = new Set();
      for (let a = 0; a < w.length; a++) for (let b = a + 3; b <= w.length; b++) {
        if (b - a === w.length) continue;
        const s = w.slice(a, b); if (!seen.has(s)) { seen.add(s); push(sub, s, i); }
      }
    }
    const lexF = {}, lexB = {}, lexPair = {};
    for (const t in data.rel) {
      const arr = data.rel[t]; const F = new Map(), Bk = new Map(), P = new Set();
      const add = (a, b) => { const key = a * 65536 + b; if (P.has(key)) return; P.add(key); push(F, a, b); push(Bk, b, a); };
      const sym = TYPES[t] && !TYPES[t].dir;
      for (let k = 0; k < arr.length; k += 2) { add(arr[k], arr[k + 1]); if (sym) add(arr[k + 1], arr[k]); }
      lexF[t] = F; lexB[t] = Bk; lexPair[t] = P;
    }
    return { words, id, nice, lem, ana, pat, del, suf, sub, lexF, lexB, lexPair };
  }

  // neighbours of word index i. side 'f': i is the "from" word, returns "to" candidates. side 'b': reverse.
  function neigh(X, t, i, side) {
    const w = X.words[i];
    switch (t) {
      case 'ANA': return (X.ana.get(sortS(w)) || []).filter(j => j !== i);
      case 'WSP': { const j = X.id.get(rev(w)); return j !== undefined && j !== i ? [j] : []; }
      case 'SWP': { const out = new Set(); for (let k = 0; k < w.length; k++) for (const j of X.pat.get(w.slice(0, k) + '_' + w.slice(k + 1)) || []) if (j !== i) out.add(j); return [...out]; }
      case 'RYM': return (X.suf.get(w.slice(-3)) || []).filter(j => j !== i);
      case 'ADD':
        if (side === 'f') return X.del.get(w) || [];
        { const out = new Set(); for (let k = 0; k < w.length; k++) { const j = X.id.get(w.slice(0, k) + w.slice(k + 1)); if (j !== undefined) out.add(j); } return [...out]; }
      case 'ZAW':
        if (side === 'f') return X.sub.get(w) || [];
        { const out = new Set(); for (let a = 0; a < w.length; a++) for (let b = a + 3; b <= w.length; b++) { if (b - a === w.length) continue; const j = X.id.get(w.slice(a, b)); if (j !== undefined) out.add(j); } return [...out]; }
      default:
        return ((side === 'f' ? X.lexF[t] : X.lexB[t]).get(i)) || [];
    }
  }

  function holds(X, t, a, b) { // a,b are strings
    if (!a || !b || a === b) return false;
    switch (t) {
      case 'ANA': return sortS(a) === sortS(b);
      case 'WSP': return rev(a) === b;
      case 'SWP': { if (a.length !== b.length) return false; let d = 0; for (let k = 0; k < a.length; k++) if (a[k] !== b[k]) d++; return d === 1; }
      case 'RYM': return a.length >= 3 && b.length >= 3 && a.slice(-3) === b.slice(-3);
      case 'ADD': { if (b.length !== a.length + 1) return false; for (let k = 0; k < b.length; k++) if (b.slice(0, k) + b.slice(k + 1) === a) return true; return false; }
      case 'ZAW': return b.length > a.length && b.includes(a);
      default: { const i = X.id.get(a), j = X.id.get(b); return i !== undefined && j !== undefined && X.lexPair[t].has(i * 65536 + j); }
    }
  }

  function rng(seed) {
    let h = 1779033703 ^ seed.length;
    for (let i = 0; i < seed.length; i++) { h = Math.imul(h ^ seed.charCodeAt(i), 3432918353); h = h << 13 | h >>> 19; }
    let a = h >>> 0;
    return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  }

  // ---- solver: arc consistency over word domains. Returns {domains, unique}
  function propagate(X, P, givens) {
    const n = P.nodes.length, D = new Array(n).fill(null);
    for (const g of givens) D[g] = new Set([P.nodes[g].i]);
    const len = P.nodes.map(nd => X.words[nd.i].length);
    const adj = P.nodes.map(() => []);
    P.edges.forEach((e, k) => { adj[e.a].push(k); adj[e.b].push(k); });
    const queue = [...givens]; const inQ = new Set(queue);
    let guard = 0;
    while (queue.length && guard++ < 2000) {
      const y = queue.shift(); inQ.delete(y);
      if (!D[y] || D[y].size > 4000) continue;
      for (const k of adj[y]) {
        const e = P.edges[k]; const x = e.a === y ? e.b : e.a; const side = e.a === y ? 'f' : 'b';
        const S = new Set();
        for (const v of D[y]) for (const j of neigh(X, e.t, v, side)) {
          if (X.words[j].length === len[x] && (!D[x] || D[x].has(j))) S.add(j);
        }
        if (!D[x] || S.size < D[x].size) { D[x] = S; if (!inQ.has(x)) { queue.push(x); inQ.add(x); } }
      }
    }
    const unique = D.every(d => d && d.size === 1);
    return { D, unique };
  }

  // Player model: each round fills every word that its filled neighbours alone pin down (tiles show word lengths).
  // chain counts rounds where nothing followed directly, so the player had to reason over empty neighbours.
  function steps(X, P, givens) {
    const n = P.nodes.length, known = new Map(givens.map(g => [g, P.nodes[g].i]));
    let rounds = 0, chain = 0;
    while (known.size < n) {
      rounds++;
      const add = [];
      for (let x = 0; x < n; x++) {
        if (known.has(x)) continue;
        const len = X.words[P.nodes[x].i].length; let S = null;
        for (const e of P.edges) {
          const y = e.a === x ? e.b : e.b === x ? e.a : -1;
          if (y < 0 || !known.has(y)) continue;
          S = new Set(neigh(X, e.t, known.get(y), e.a === y ? 'f' : 'b').filter(j => X.words[j].length === len && (!S || S.has(j))));
        }
        if (S && S.size === 1) add.push([x, [...S][0]]);
      }
      if (!add.length) {
        chain++;
        propagate(X, P, [...known.keys()]).D.forEach((d, k) => { if (!known.has(k) && d && d.size === 1) add.push([k, [...d][0]]); });
        if (!add.length) return { rounds, chain: Infinity };
      }
      for (const [k, v] of add) known.set(k, v);
    }
    return { rounds, chain };
  }

  const LEVELS = {
    // chain: 0 = every word follows directly from filled neighbours, 1 = some step needs chain reasoning (see steps())
    1: { name: 'Łatwy', nodes: [6, 7], loops: 0, rank: 6000, givens: 3, rows: 3, chain: 0 },
    2: { name: 'Średni', nodes: [7, 8], loops: 1, rank: 12000, givens: 3, rows: 4 },
    3: { name: 'Trudny', nodes: [8, 10], loops: 2, rank: 22000, givens: 3, rows: 4, chain: 1 },
  };
  const COLS = 3;

  function generate(X, seed, level, opts = {}) {
    const L = LEVELS[level]; const R = rng(seed + ':' + level);
    const pick = a => a[Math.floor(R() * a.length)];
    // der types: the "to" word is easy to guess from the "from" word (kot -> kotek, lekarz -> lekarka), so it may be
    // rarer; within the plain rank limit there are only ~10 such pairs per type at level 1
    const okWord = (j, t, far) => j < L.rank * (far ? 3 : 1) && X.words[j].length <= 8 && (X.words[j].length > 3 || j < 2500) &&
      (TYPES[t || 'ANA'].lex ? X.nice[j] !== '0' : X.nice[j] === '2');
    const family = (a, b) => { if (X.lem[a] === X.lem[b]) return true; const A = X.words[a], B = X.words[b]; let p = 0; while (p < A.length && A[p] === B[p]) p++; return p >= 4 && Math.min(A.length, B.length) >= 5; };
    const fine = (t, a, b) => TYPES[t].lex || (!family(a, b) && (t !== 'RYM' || (X.nice[a] === '2' && X.nice[b] === '2')));
    const seeds = []; for (let j = 0; j < Math.min(L.rank, 4000); j++) if (okWord(j) && X.words[j].length >= 4 && X.words[j].length <= 6) seeds.push(j);
    const tmax = opts.tries || 400;
    for (let attempt = 0; attempt < tmax; attempt++) {
      const target = L.nodes[0] + Math.floor(R() * (L.nodes[1] - L.nodes[0] + 1));
      const rows = L.rows;
      const cellOf = new Map(); // "c,r" -> node
      const nodes = [], edges = [], used = new Set(), diag = new Set(), typeCount = {};
      const s0 = pick(seeds);
      const c0 = [Math.floor(R() * COLS), Math.floor(R() * rows)];
      nodes.push({ i: s0, c: c0[0], r: c0[1] }); used.add(s0); cellOf.set(c0 + '', 0);
      const canLink = (p, q) => { // cells adjacent and not crossing
        const dc = q[0] - p[0], dr = q[1] - p[1];
        if (Math.abs(dc) > 1 || Math.abs(dr) > 1 || (dc === 0 && dr === 0)) return false;
        if (dc && dr) { const sq = Math.min(p[0], q[0]) + ',' + Math.min(p[1], q[1]); if (diag.has(sq)) return false; }
        return true;
      };
      const markLink = (p, q) => { if (p[0] !== q[0] && p[1] !== q[1]) diag.add(Math.min(p[0], q[0]) + ',' + Math.min(p[1], q[1])); };
      const tnames = Object.keys(TYPES);
      let stuck = 0;
      while (nodes.length < target && stuck < 60) {
        // nodes that still have a free neighbouring cell, in random order (Fisher–Yates)
        const grow = [];
        nodes.forEach((U, u) => {
          const free = [];
          for (let dc = -1; dc <= 1; dc++) for (let dr = -1; dr <= 1; dr++) {
            const q = [U.c + dc, U.r + dr];
            if (q[0] < 0 || q[0] >= COLS || q[1] < 0 || q[1] >= rows || cellOf.has(q + '')) continue;
            if (!canLink([U.c, U.r], q)) continue;
            free.push(q);
          }
          if (free.length) grow.push([u, free]);
        });
        if (!grow.length) break;
        for (let k = grow.length - 1; k > 0; k--) { const j = Math.floor(R() * (k + 1)); [grow[k], grow[j]] = [grow[j], grow[k]]; }
        // weighted type order, penalise repeats. Each type is tried on every node before the next type: lexical types
        // exist for few words (DOK, SYN, ANT ~5%), so trying only one random node let the common types (SWP, RYM, MN) win.
        const order = tnames.map(t => [t, TYPES[t].w * R() / (1 + 2 * (typeCount[t] || 0))]).sort((a, b) => b[1] - a[1]).map(x => x[0]);
        let placed = false;
        for (const t of order) {
          if (t === 'RYM' && (typeCount.RYM || 0) >= 2) continue;
          for (const [u, free] of grow) {
            const U = nodes[u];
            const dirs = TYPES[t].dir ? (R() < .5 ? ['f', 'b'] : ['b', 'f']) : ['f'];
            for (const side of dirs) {
              let cands = neigh(X, t, U.i, side).filter(j => okWord(j, t, side === 'f' && TYPES[t].der) && !used.has(j) && fine(t, U.i, j));
              if (t === 'RYM') cands = cands.filter(j => j < L.rank / 2);
              if (!cands.length) continue;
              // prefer orthogonal cells. Draw the random keys first: a comparator that calls R() makes the result depend on
              // the engine's sort internals, and Node and browsers then generate different puzzles for the same code.
              const key = free.map(p => (p[0] !== U.c && p[1] !== U.r) + (R() - .5) * 1.2);
              const cell = free[key.indexOf(Math.min(...key))];
              const v = pick(cands);
              const vi = nodes.length;
              nodes.push({ i: v, c: cell[0], r: cell[1] }); used.add(v); cellOf.set(cell + '', vi);
              edges.push(side === 'f' ? { a: u, b: vi, t } : { a: vi, b: u, t });
              markLink([U.c, U.r], cell); typeCount[t] = (typeCount[t] || 0) + 1;
              placed = true; break;
            }
            if (placed) break;
          }
          if (placed) break;
        }
        if (!placed) stuck++;
      }
      if (nodes.length < target) continue;
      // loops: add relations between adjacent unlinked nodes
      let loops = 0;
      const pairs = [];
      for (let a = 0; a < nodes.length; a++) for (let b = a + 1; b < nodes.length; b++) {
        if (edges.some(e => (e.a === a && e.b === b) || (e.a === b && e.b === a))) continue;
        const p = [nodes[a].c, nodes[a].r], q = [nodes[b].c, nodes[b].r];
        if (!canLink(p, q)) continue;
        pairs.push([a, b]);
      }
      for (let k = pairs.length - 1; k > 0; k--) { const j = Math.floor(R() * (k + 1)); [pairs[k], pairs[j]] = [pairs[j], pairs[k]]; }  // Fisher–Yates, engine-independent
      for (const [a, b] of pairs) {
        if (loops >= L.loops) break;
        const wa = X.words[nodes[a].i], wb = X.words[nodes[b].i];
        for (const t of tnames) {
          let e = null;
          if (holds(X, t, wa, wb)) e = { a, b, t }; else if (TYPES[t].dir && holds(X, t, wb, wa)) e = { a: b, b: a, t };
          if (e && t === 'RYM' && (typeCount.RYM || 0) >= 2) e = null;
          if (e && fine(t, nodes[a].i, nodes[b].i) && !(t === 'RYM' && R() < .5)) { typeCount[t] = (typeCount[t] || 0) + 1; edges.push(e); markLink([nodes[a].c, nodes[a].r], [nodes[b].c, nodes[b].r]); loops++; break; }
        }
      }
      if (loops < Math.min(L.loops, 1) && level > 1 && attempt < tmax * .7) continue;
      const P = { nodes, edges, rows, cols: COLS, level, seed };
      // choose givens: start with one random node; add the most ambiguous until propagation is unique
      const givens = [Math.floor(R() * nodes.length)];
      let res = propagate(X, P, givens);
      while (!res.unique && givens.length < L.givens) {
        let best = -1, bs = -1;
        res.D.forEach((d, k) => { if (givens.includes(k)) return; const s = d ? d.size : 1e9; if (s > bs) { bs = s; best = k; } });
        givens.push(best); res = propagate(X, P, givens);
      }
      if (!res.unique) continue;
      // sanity: solution inside domains
      if (!res.D.every((d, k) => d.has(nodes[k].i))) continue;
      if (L.chain !== undefined) {
        let h = steps(X, P, givens);
        if (!L.chain && h.chain) {  // easy: one more given where it removes the chain step, starting at a random node
          const o = Math.floor(R() * nodes.length);
          for (let k = 0; k < nodes.length && h.chain; k++) {
            const g = (o + k) % nodes.length; if (givens.includes(g)) continue;
            const h2 = steps(X, P, [...givens, g]); if (!h2.chain) { givens.push(g); h = h2; }
          }
        }
        if (!h.chain !== !L.chain && attempt < tmax * .7) continue;
      }
      P.givens = givens; P.attempts = attempt + 1;
      P.solution = nodes.map(n => X.words[n.i]);
      return P;
    }
    return null;
  }

  const api = { TYPES, LEVELS, buildIndex, neigh, holds, generate, propagate, steps, rng };
  if (typeof module !== 'undefined') module.exports = api; else root.Splot = api;
})(typeof self !== 'undefined' ? self : this);
