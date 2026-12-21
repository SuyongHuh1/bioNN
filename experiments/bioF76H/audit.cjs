"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const code=fs.readFileSync('run.cjs','utf8').split('const first=Number')[0]
 .replace("src.split('function trial(')[0]",`src.split('function trial(')[0].replace("function fast(w,row){","function fast(w,row){return run(w,row);")`)
 .replace(/let last=-1;[\s\S]*?let cancel=0;/,`const u=Uint32Array.from({length:M},()=>g());
     for(const q of valid)if(u[q]/Z < -Math.expm1(-p[q]/16))ed.push(q);
    }
    let cancel=0;`)
 .replace(/let sum=0;[\s\S]*?a.y.push/, `let a1=0,a0=0;
     for(let t=0;t<22;t++){
      const k=(t+3)*N,arrived=x[k+off[q]];
      if(arrived){if(x[k+Math.floor(q/8)])a1++;else a0++}
     }
     const sum=a1-a0;
     a.y.push`)
 .replace('score(q,[1,2,3,4])<0','pending.get(q).y.map((z,i)=>z*(i+1)).reduce((x,y)=>x+y)<0');
assert(code.includes('Uint32Array.from')&&code.includes('return run(w,row)')&&code.includes('a1-a0'));
const sim=Function('require',code+';return simulate')(require);
const seed=Number(process.argv[2]);
const rows=[0,5].flatMap(t=>[0,1].flatMap(v=>sim(seed,t,v)));
assert.equal(rows.map(x=>x.join(',')+'\n').join(''),fs.readFileSync(seed+'.csv','utf8'));
console.log(seed,rows.filter(x=>x[0]=='D').length);
