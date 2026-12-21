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
  while(true){rows=order(key).slice(0,32);if(!seen.has(rows.slice(0,16).join('')))break;key+=1e7}
  seen.add(rows.slice(0,16).join(''));log.push(['R',r,key,rows.join('')]);
  let event;
  function play(start,t0,mode,skip=-1){
   const w=start.slice();reset();
   if(skip>=0)flip(w,skip);
   let initial=mask(w,rev),m=initial,path=[],changes=0,first=true;
   for(let t=t0;t<t0+16;t++){
    const j=rows[t]+4,ed=[];
    if((fast(w,j)>0)!=label(j,rev)){
     const p=change(w,age),g=rng(1e9+512*id+16*(2*r+1)+t);
     let last=-1;
     for(let q of valid)if(p[q]>0){
      assert(q>last);while(++last<q)g();
      if(g()/Z < -Math.expm1(-p[q]/16))ed.push(q)
     }
     if(ed.length>=2&&(mode=='W'||mode=='U')){
      rng(2e9+512*id+32*r+t).shuffle(ed);
      const omit=mode=='W'?ed.reduce((a,b)=>p[a]<=p[b]?a:b):ed[0];
      ed.splice(ed.indexOf(omit),1);
     }
     for(let q of ed)flip(w,q);
     if(ed.length)m=mask(w,rev);
     changes+=ed.length;
    }
    path.push(m);
    if(first&&mode=='F'){
     const l=!!(base&15&~m),b=count(m)>count(base);
     if(l&&b)event={w:w.slice(),t,ed};
     if(l||b)first=false;
    }
   }
   log.push([mode,skip,initial,changes,...path]);
  }
  for(let mode of ['F','W','U'])play(w0,0,mode);
  if(event){
   const {w,t,ed}=event;
   log.push(['E',t,...ed]);
   for(let q of [-1,...ed])play(w,t+1,'D',q)
  }
 }
 return log;
}
const first=Number(process.argv[2]);
for(let seed=first;seed<first+8;seed++){
 let lines=[0,5].flatMap(type=>[0,1].flatMap(rev=>simulate(seed,type,rev)));
 fs.writeFileSync(seed+'.csv',lines.map(a=>a.join(',')+'\n').join(''),{flag:'wx'});
}
