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
  function update(w,t){
   const j=rows[t]+4,ed=[];
   if((fast(w,j)>0)!=label(j,rev)){
    const p=change(w,age),g=rng(1e9+512*id+16*(2*r+1)+t);
    let last=-1;
    for(let q of valid)if(p[q]>0){
     assert(q>last);while(++last<q)g();
     if(g()/Z < -Math.expm1(-p[q]/16)){flip(w,q);ed.push(q)}
    }
   }
   return ed
  }
  const w=w0.slice();reset();let t=0,ed=[];
  for(;t<16;t++){ed=update(w,t);if(ed.length)break}
  log.push(['E',t,...ed]);if(!ed.length)continue;
  const q=ed[rng(2e9+8*id+r).pick(ed.length)],g=rng(3e9+8*id+r);
  const map=new Int32Array(M).fill(-1);
  for(const value of [-2,-1,1,2]){
   const keys=valid.filter(k=>k!==q&&w[k]===value),vals=g.shuffle(keys.slice());
   keys.forEach((k,i)=>map[k]=vals[i]);
  }
  const z=mask(w,rev),schedule=[];
  log.push(['Q',q,w[q],z]);
  for(let j=4;j<8;j++){const f=fast(w,j);log.push(['Z',j,f,change(w,age)[q]])}
  const live=new Int32Array(M).fill(-1),used=new Set([q]),cg=rng(3500000000+8*id+r);
  function activity(k){
   let n=0;for(let at=3*N;at<25*N;at+=N)n+=32*x[at+off[k]]+x[at+(k>>3)];
   return n
  }
  for(const mode of ['P','U','C']){
   const a=w.slice();reset();let m=z;
   for(let h=1;h<=16;h++){
    const j=rows[t+h]+4,score=fast(a,j),p=change(a,age),v=p[q];
    const edits=[],pairs=[];
    if(mode=='P'){
     const u=rng(1e9+512*id+16*(2*r+1)+t+h);
     if((score>0)!=label(j,rev)){
      let last=-1;
      for(let k of valid)if(p[k]>0){
       while(++last<k)u();
       if(u()/Z < -Math.expm1(-p[k]/16)&&k!==q)edits.push(k);
      }
     }
     schedule.push(edits.map(k=>[map[k],a[k],k,activity(k)]));
    }else for(let [k,value,source,target] of schedule[h-1]){
     if(mode=='C'){
      k=live[source];
      if(k<0){
       const pool=[],exact=[];
       for(const l of valid)if(!used.has(l)&&w[l]===value){
        pool.push(l);if(activity(l)===target)exact.push(l);
       }
       const options=exact.length?exact:pool;assert(options.length);
       live[source]=k=options[cg.pick(options.length)];used.add(k);
      }
      pairs.push(target,activity(k));
     }
     assert.equal(a[k],value);edits.push(k);
    }
    assert(!edits.includes(q)&&new Set(edits).size==edits.length);
    if(mode=='C')log.push(['D',h,...pairs]);
    for(let k of edits)flip(a,k);
    if(edits.length)m=mask(a,rev);
    assert.equal(a[q],w[q]);log.push([mode,h,score,v,m,...edits]);
   }
  }
 }
 return log;
}
const first=Number(process.argv[2]);
for(let seed=first;seed<first+8;seed++){
 let lines=[0,5].flatMap(type=>[0,1].flatMap(rev=>simulate(seed,type,rev)));
 fs.writeFileSync(seed+'.csv',lines.map(a=>a.join(',')+'\n').join(''),{flag:'wx'});
}
