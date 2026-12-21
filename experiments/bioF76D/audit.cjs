"use strict";
// For seed 44000 recompute every trajectory densely and use the original
// step loop with a callback indexed by edge for B. A's MT ignores arguments.
const fs=require('node:fs'),assert=require('node:assert');
const code=fs.readFileSync('run.cjs','utf8').split('const first=Number')[0]
 .replace("src.split('function trial(')[0]",`src.split('function trial(')[0]
 .replace("function fast(w,row){","function fast(w,row){return run(w,row);")
 .replace("&&r()/Z","&&r(q)/Z")`)
 .replace(/let edits=0;[\s\S]*?count\+=edits;/,
 'const edits=step(w,age,q=>draws[b][t][q],good).length;count+=edits;');
assert(code.includes('return run(w,row);') && code.includes('q=>draws'));
const sim=Function('require',code+';return simulate')(require);
const observed=fs.readFileSync('44000.csv','utf8');
const expected=[0,5].flatMap(t=>[0,1].flatMap(v=>sim(44000,t,v))).map(a=>a.join(',')+'\n').join('');
assert(observed===expected);
console.log('44000 dense replay and callback matched');
