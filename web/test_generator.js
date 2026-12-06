const W=require('./engine.js'); const fs=require('fs');
// A sort comparator that draws random numbers depends on the JS engine's sort internals, so Node (this test)
// and browsers would build different puzzles for the same code. Draw keys first, or shuffle with Fisher–Yates.
if(/\.sort\([^;]*\bR\(\)/.test(fs.readFileSync(__dirname+'/engine.js','utf8'))) throw new Error('engine.js: R() inside a sort comparator');
const X=W.buildIndex(JSON.parse(fs.readFileSync(__dirname+'/splot-data.json','utf8')));
const tc={};
for(const lv of [1,2,3]){ let fails=0,ms=[],chain=0; const giv={};
 for(let s=0;s<60;s++){ const t=Date.now(); const P=W.generate(X,'q'+s,lv); ms.push(Date.now()-t); if(!P){fails++;continue;}
  P.edges.forEach(e=>tc[e.t]=(tc[e.t]||0)+1);
  const h=W.steps(X,P,P.givens); chain+=h.chain>0; giv[P.givens.length]=(giv[P.givens.length]||0)+1;
  if(s<3) console.log(lv,P.edges.map(e=>`${P.solution[e.a]} -${e.t}-> ${P.solution[e.b]}`).join('; '));
 }
 ms.sort((a,b)=>a-b); console.log('level',lv,'fails',fails,'median',ms[30],'max',ms[59],'chain reasoning',chain+'/'+(60-fails),'givens',JSON.stringify(giv));
}
console.log(tc);
