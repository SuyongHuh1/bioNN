"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const code=fs.readFileSync('run.cjs','utf8').split('const first=Number')[0]
 .replace("src.split('function trial(')[0]",`src.split('function trial(')[0].replace("function fast(w,row){","function fast(w,row){return run(w,row);")`)
 .replace(/let last=-1;[\s\S]*?if\(ed.length>=2/, `const u=Uint32Array.from({length:M},()=>g());
     for(const q of valid)if(u[q]/Z < -Math.expm1(-p[q]/16))ed.push(q);
     if(ed.length>=2`)
 .replace("ed.reduce((a,b)=>p[a]<=p[b]?a:b)","ed.slice().sort((a,b)=>p[a]-p[b])[0]");
assert(code.includes('Uint32Array.from')&&code.includes('return run(w,row)')&&code.includes('sort('));
const sim=Function('require',code+';return simulate')(require);
const seed=Number(process.argv[2]);
const rows=[0,5].flatMap(t=>[0,1].flatMap(v=>sim(seed,t,v)));
assert.equal(rows.map(x=>x.join(',')+'\n').join(''),fs.readFileSync(seed+'.csv','utf8'));
console.log(seed,rows.filter(x=>x[0]=='E').length);
