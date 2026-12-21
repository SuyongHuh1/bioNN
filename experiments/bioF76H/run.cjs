"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const {seq,N,M,Z,rng,order,circuit}=Function(src.split('function trial(')[0]+';return {seq,N,M,Z,rng,order,circuit}')();
function simulate(seed,type,rev){
 const net=circuit(seed,type),{mask,trainA,step,fast,change,flip,label,reset,valid,x,v,off,th,init}=net;
 const w0=trainA(rev),base=mask(w0,rev),id=seed*16+type*2+rev;
 const log=[['B',seed,type,rev,base]],seen=new Set(),age=new Uint8Array(M);
 const count=m=>seq(4).filter(i=>m&(16<<i)).length;
 for(let r of seq(4)){
  let key=1e8+100*id+2*r+1,rows;
  while(true){rows=order(key).slice(0,32);if(!seen.has(rows.slice(0,16).join('')))break;key+=1e7}
  seen.add(rows.slice(0,16).join(''));log.push(['R',r,key,rows.join('')]);
  for(const mode of 'FHSU'){
   const w=w0.slice(),pending=new Map();reset();
   let m=base,first=true;
   for(let t=0;t<32;t++){
    const j=rows[t]+4,good=(fast(w,j)>0)==label(j,rev),ed=[];
    for(const [q,a] of pending){
     let sum=0;
     for(let at=3*N;at<25*N;at+=N)if(x[at+off[q]])sum+=2*x[at+(q>>3)]-1;
     a.y.push(Math.sign(sum)*a.sign*(good?1:-1));
    }
    if(!good){
     const p=change(w,age),g=rng(1e9+512*id+16*(2*r+1)+t);
     let last=-1;
     for(let q of valid)if(p[q]>0){
      assert(q>last);while(++last<q)g();
      if(g()/Z < -Math.expm1(-p[q]/16))ed.push(q)
     }
    }
    let cancel=0;
    for(let q of ed){
     let old=w[q];flip(w,q);
     if(mode!='F'){
      if(pending.delete(q))cancel++;
      pending.set(q,{sign:Math.sign(w[q]-old),y:[]})
     }
    }
    const due=[...pending.keys()].filter(q=>pending.get(q).y.length==4);
    let undo=[];
    if(due.length){
     const g=rng(2e9+512*id+32*r+t),rank=g.shuffle(due.slice()),weights=g.shuffle([1,2,3,4]);
     const score=(q,b)=>pending.get(q).y.reduce((a,h,i)=>a+h*b[i],0);
     const H=due.filter(q=>score(q,[1,2,3,4])<0),k=H.length;
     const S=rank.slice().sort((q,z)=>score(q,weights)-score(z,weights)).slice(0,k),U=rank.slice(0,k);
     if(mode=='H'&&first&&k&&k<due.length){
      first=false;
      const test=a=>{for(let q of a)flip(w,q);let y=mask(w,rev);for(let q of a)flip(w,q);return y};
      log.push(['D',t,k,test(H),test(S),test(U),test([]),+S.some(q=>!H.includes(q)),+U.some(q=>!H.includes(q)),weights.join(''),...due.map(q=>q+':'+pending.get(q).y.map(y=>1+y).join(''))]);
     }
     undo={H,S,U}[mode];for(let q of due)pending.delete(q);
     for(let q of undo)flip(w,q);
    }
    if(ed.length||undo.length)m=mask(w,rev);
    log.push([mode,t,m,cancel,due.length,ed.join('.'),undo.join('.')]);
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
