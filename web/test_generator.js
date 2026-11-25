const W=require('./engine.js'); const fs=require('fs');
const X=W.buildIndex(JSON.parse(fs.readFileSync(__dirname+'/splot-data.json','utf8')));
const tc={};
for(const lv of [1,2,3]){ let fails=0,ms=[];
 for(let s=0;s<60;s++){ const t=Date.now(); const P=W.generate(X,'q'+s,lv); ms.push(Date.now()-t); if(!P){fails++;continue;}
  P.edges.forEach(e=>tc[e.t]=(tc[e.t]||0)+1);
  if(s<3) console.log(lv,P.edges.map(e=>`${P.solution[e.a]} -${e.t}-> ${P.solution[e.b]}`).join('; '));
 }
 ms.sort((a,b)=>a-b); console.log('level',lv,'fails',fails,'median',ms[30],'max',ms[59]);
}
console.log(tc);
