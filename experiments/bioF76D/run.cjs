"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const {seq,N,M,Z,rng,order,circuit}=Function(src.split('function trial(')[0]+';return {seq,N,M,Z,rng,order,circuit}')();
function simulate(seed,type,rev){
 const net=circuit(seed,type),{mask,trainA,step,fast,change,flip,label,reset,valid,x,v,off,th,init}=net;
 const w0=trainA(rev),base=mask(w0,rev),id=seed*16+type*2+rev;
 const wrong=rng(id+100).shuffle(seq(4).filter(i=>!(base&(16<<i))).map(i=>i+4));
 const log=[['H',seed,type,rev,base,rng(2e7+id).shuffle(seq(4)).join('')]];
 if(!wrong.length)return log.concat([['X','perfect']]);
 const states=[],sets=new Set(),age=new Uint8Array(M);
 for(let k of seq(4)){
  let w=w0.slice(),used=new Set(),draw=rng(1e7+10*id+k);reset();
  for(let t=0;t<32&&used.size<8;t++){
   let j=wrong[t%wrong.length];assert((fast(w,j)>0)!=label(j,rev));
   let p=change(w,age),sum=0,items=[];
   for(let q of valid)if(p[q]>0&&!used.has(q)){sum+=p[q];items.push(q)}
   if(!items.length){log.push(['D',k,t,j,-1,base,0,0]);continue}
   let u=draw()/Z*sum,q=items.at(-1);
   for(let f of items)if((u-=p[f])<0){q=f;break}
   let n=0,b=0,i=q>>3;
   for(let a=3*N+i;a<25*N;a+=N)if(x[a-i+off[q]]){
    n++;b+=Number(+(v[a]+3*init[q]-2*w[q]>=th[i])!=x[a]);
   }
   assert(n);flip(w,q);let result=mask(w,rev);
   log.push(['D',k,t,j,q,result,b,n]);
   if(result==base)used.add(q);else flip(w,q);
  }
  if(used.size==8){states.push(w);sets.add([...used].sort().join(','))}
 }
 if(sets.size<4)return log.concat([['X',states.length<4?'short':'duplicate']]);
 states.push(w0);
 const seen=new Set();
 for(let r of seq(12)){
  const orders=seq(2).map(a=>{
   let key=1e8+100*id+2*r+a,rows;
   while(true){rows=order(key).slice(0,16);if(!seen.has(rows.join('')))break;key+=1e7}
   seen.add(rows.join(''));log.push(['R',r,a,key,rows.join('')]);
   return rows;
  });
  const draws=seq(2).map(b=>seq(16).map(t=>{
   const g=rng(1e9+512*id+16*(2*r+b)+t),u=new Uint32Array(M);
   for(let q=0;q<M;q++)u[q]=g();
   return u;
  }));
  for(let a of [0,1])for(let b of [0,1])for(let k of seq(5)){
   let w=states[k].slice(),path=[],count=0;reset();assert.equal(mask(w,rev),base);
   for(let t of seq(16)){
    const j=orders[a][t]+4,good=(fast(w,j)>0)==label(j,rev);
    let edits=0;
    if(!good){
     const p=change(w,age),u=draws[b][t];
     for(let q of valid)if(p[q]>0&&u[q]/Z < -Math.expm1(-p[q]/16)){
      flip(w,q);edits++;
     }
    }
    count+=edits;path.push(edits?mask(w,rev):path.at(-1)??base);
   }
   log.push(['E',r,a,b,k,count,...path]);
  }
 }
 return log;
}
const first=Number(process.argv[2]);
for(let seed=first;seed<first+8;seed++){
 let lines=[0,5].flatMap(type=>[0,1].flatMap(rev=>simulate(seed,type,rev)));
 fs.writeFileSync(seed+'.csv',lines.map(a=>a.join(',')+'\n').join(''),{flag:'wx'});
}
