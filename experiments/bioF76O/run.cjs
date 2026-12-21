"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const core=src.split('function trial(')[0];
const {seq,N,M,Z,rng,order,circuit}=Function(core+';return {seq,N,M,Z,rng,order,circuit}')();
function simulate(seed,type,rev){
 const net=circuit(seed,type),{mask,trainA,step,fast,change,flip,label,reset,valid,x,v,off,th,init}=net;
 const w0=trainA(rev),base=mask(w0,rev),id=seed*16+type*2+rev;
 const log=[['B',seed,type,rev,base]],seen=new Set(),age=new Uint8Array(M);
 const count=m=>seq(4).filter(i=>m&(16<<i)).length;
 for(let r of seq(4)){
  let key=1e8+100*id+2*r+1,rows;
  while(true){rows=order(key).slice(0,32);if(!seen.has(rows.slice(0,16).join('')))break;key+=1e7}
  seen.add(rows.slice(0,16).join(''));log.push(['R',r,key,rows.join('')]);
  function update(w,t,lock=-1){
   const j=rows[t]+4,ed=[];
   if((fast(w,j)>0)!=label(j,rev)){
    const p=change(w,age),g=rng(1e9+512*id+16*(2*r+1)+t);
    let last=-1;
    for(let q of valid)if(p[q]>0){
     assert(q>last);while(++last<q)g();
     if(g()/Z < -Math.expm1(-p[q]/16)&&q!==lock){if(lock<0)flip(w,q);ed.push(q)}
    }
   }
   return ed
  }
  const w=w0.slice();reset();let t=0,ed=[];
  for(;t<16;t++){ed=update(w,t);if(ed.length)break}
  log.push(['E',t,...ed]);if(!ed.length)continue;
  const q=ed[rng(2e9+8*id+r).pick(ed.length)],g=rng(3e9+8*id+r);
  const z=mask(w,rev);log.push(['Q',q,w[q],z]);
  let h=1,P=[];
  for(;h<=16;h++){P=update(w,t+h,q);if(P.length)break}
  log.push(['H',h,...P]);if(!P.length)continue;
  function activity(k){
   let n=0;for(let at=3*N;at<25*N;at+=N)n+=32*x[at+off[k]]+x[at+(k>>3)];
   return n
  }
  const C=P.slice(),U=P.slice(),bins=new Map(),pools=new Map(),chosen=new Set([...P,q]);
  const keyOf=k=>w[k]*1024+activity(k);
  for(let k of valid)if(!chosen.has(k)){
   let b=keyOf(k);
   if(!bins.has(b))bins.set(b,[]);
   if(!pools.has(w[k]))pools.set(w[k],[]);
   bins.get(b).push(k);pools.get(w[k]).push(k);
  }
  function draw(a){let i=g.pick(a.length),v=a[i];a[i]=a[a.length-1];a.pop();return v}
  for(let i of g.shuffle(seq(P.length))){
   let k=P[i],b=bins.get(keyOf(k));
   if(b&&b.length){C[i]=draw(b);U[i]=draw(pools.get(w[k]))}
  }
  for(let i of seq(P.length)){
   assert.equal(keyOf(P[i]),keyOf(C[i]));assert.equal(w[P[i]],w[U[i]]);
   log.push(['D',P[i],C[i],U[i],w[P[i]],activity(P[i]),activity(C[i]),activity(U[i])]);
  }
  for(let [mode,edits] of Object.entries({Z:[],P,C,U})){
   const a=w.slice();reset();assert(!edits.includes(q)&&new Set(edits).size==edits.length);
   for(let k of edits)flip(a,k);
   const m=mask(a,rev),arr=[];
   for(let j=4;j<8;j++)arr.push(fast(a,j),change(a,age)[q]);
   log.push([mode,m,...arr]);
  }
 }
 return log;
}
const first=Number(process.argv[2]);
for(let seed=first;seed<first+8;seed++){
 let lines=[0,5].flatMap(type=>[0,1].flatMap(rev=>simulate(seed,type,rev)));
 fs.writeFileSync(seed+'.csv',lines.map(a=>a.join(',')+'\n').join(''),{flag:'wx'});
}
