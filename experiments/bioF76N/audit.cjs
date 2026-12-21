"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const core=src.split('function trial(')[0];
const {seq,N,M,Z,rng,order,circuit}=Function(core+';return {seq,N,M,Z,rng,order,circuit}')();

const seed=Number(process.argv[2]),lines=fs.readFileSync(seed+'.csv','utf8').trim().split('\n');
let checks=0,edits=0;
function read(kind){const [k,...a]=lines.shift().split(',');assert.equal(k,kind);return a.map(Number)}
while(lines.length){
 const [s,typ,rev,base]=read('B'),net=circuit(seed,typ),initial=net.trainA(rev),id=seed*16+2*typ+rev;
 assert.equal(s,seed);
 function mask(w){let m=0;for(let j=0;j<8;j++)m|=Number((net.run(w,j)>0)==net.label(j,rev))<<j;return m}
 assert.equal(mask(initial),base);
 for(let r=0;r<4;r++){
  const [rr,key]=read('R'),rows=order(key).map(i=>i+4);
  const [t,...ed]=read('E'),w=initial.slice();
  const age=new Uint8Array(M);
  function propose(a,b,lock){
   const j=rows[b],score=net.run(a,j),p=net.change(a,age);
   const gen=rng(1e9+512*id+16*(2*r+1)+b),draw=Uint32Array.from({length:M},()=>gen());
   const updates=(score>0)==net.label(j,rev)?[]:net.valid.filter(i=>i!=lock&&draw[i]/Z < -Math.expm1(-p[i]/16));
   return [score,p[lock],updates];
  }
  for(let b=0;b<=Math.min(15,t);b++)assert.deepEqual(propose(w,b,-1)[2],b==t?ed:[]);
  if(!ed.length)continue;
  for(let q of ed)net.flip(w,q);
  const [q,value,z]=read('Q');
  assert.equal(q,ed[rng(2e9+8*id+r).pick(ed.length)]);
  assert.equal(w[q],value);assert.equal(mask(w),z);
  for(let j=4;j<8;j++)assert.deepEqual(read('Z'),[j,net.run(w,j),net.change(w,age)[q]]);
  const trace=[],pre=[];
  function act(k){let n=0;for(let t=3;t<25;t++)n+=32*net.x[t*N+net.off[k]]+net.x[t*N+(k>>3)];return n};
  for(let mode of ['P','U','C']){
   const a=w.slice();
   for(let i=1;i<=16;i++){
    const D=mode=='C'?read('D'):[];
    const [h,f,p,m,...targets]=read(mode),b=t+i;
    assert.equal(h,i);assert(!targets.includes(q));
    if(mode=='P'){
     assert.deepEqual(propose(a,b,q),[f,p,targets]);pre.push(targets.map(act));trace.push(targets.map(j=>a[j]));
    }else{
     assert.equal(net.run(a,rows[b]),f);assert.equal(net.change(a,age)[q],p);
     assert.deepEqual(targets.map(j=>a[j]),trace[i-1]);edits+=targets.length;
    }
    if(mode=='C')assert.deepEqual(D,[h,...targets.flatMap((j,l)=>[pre[i-1][l],act(j)])]);
    for(let j of targets)net.flip(a,j);
    assert.equal(mask(a),m);checks++;
   }
  }
 }
}
console.log(seed,checks,edits)
