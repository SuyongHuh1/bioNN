"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const {seq,N,M,Z,rng,order,circuit}=Function(src.split('function trial(')[0]+';return {seq,N,M,Z,rng,order,circuit}')();
function simulate(seed,type,rev){
 const net=circuit(seed,type),{mask,trainA,step,fast,change,flip,label,reset,valid,x,v,off,th,init}=net;
 const w0=trainA(rev),base=mask(w0,rev),id=seed*16+type*2+rev;
 const log=[['H',seed,type,rev,base]],seen=new Set(),age=new Uint8Array(M);
 const count=m=>seq(4).filter(i=>m&(16<<i)).length;
 for(let r of seq(4)){
  let key=1e8+100*id+2*r+1,rows;
  while(true){rows=order(key).slice(0,16);if(!seen.has(rows.join('')))break;key+=1e7}
  seen.add(rows.join(''));log.push(['R',r,key,rows.join('')]);
  const w=w0.slice();reset();
  const read=()=>seq(8).map(j=>fast(w,j));
  let prev=read(),lost=false,gained=false;
  for(let t of seq(16)){
   const j=rows[t]+4,ed=[];
   if((fast(w,j)>0)!=label(j,rev)){
    const p=change(w,age),g=rng(1e9+512*id+16*(2*r+1)+t);
    let last=-1;
    for(let q of valid)if(p[q]>0){
     assert(q>last);while(++last<q)g();
     if(g()/Z < -Math.expm1(-p[q]/16)){flip(w,q);ed.push(q)}
    }
   }
   const full=ed.length?read():prev,m=full.reduce((a,s,i)=>a|(((s>0)==label(i,rev))<<i),0);
   const l=!lost&&!!(base&15&~m),b=!gained&&count(m)>count(base);
   log.push(['T',t,m,...ed]);
   if(l||b){
    assert(ed.length);log.push(['E',+l,+b,...prev,...full]);
    const minus=ed.map(q=>{flip(w,q);let v=read();flip(w,q);return v});
    for(let q of ed)flip(w,q);
    assert.deepEqual(read(),prev);
    ed.forEach((q,i)=>{flip(w,q);log.push(['C',q,...read(),...minus[i]]);flip(w,q)});
    for(let q of ed)flip(w,q);
    assert.deepEqual(read(),full);
    lost||=l;gained||=b;
   }
   prev=full;
  }
 }
 return log;
}
const first=Number(process.argv[2]);
for(let seed=first;seed<first+8;seed++){
 let lines=[0,5].flatMap(type=>[0,1].flatMap(rev=>simulate(seed,type,rev)));
 fs.writeFileSync(seed+'.csv',lines.map(a=>a.join(',')+'\n').join(''),{flag:'wx'});
}
