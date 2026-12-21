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
  const [h,...P]=read('H');
  for(let b=1;b<=Math.min(h,16);b++)assert.deepEqual(propose(w,t+b,q)[2],b==h?P:[]);
  if(!P.length)continue;
  const C=[],U=[],group=new Map();
  function act(i){
   let tx=0,rx=0;
   for(let t=0;t<22;t++){
    tx+=net.x[(t+3)*N+net.off[i]];
    rx+=net.x[(t+3)*N+Math.floor(i/8)];
   }
   return tx*32+rx;
  }
  for(let i of net.valid)if(i!=q){
   const key=[w[i],act(i)].join('/');
   if(!group.has(key))group.set(key,[0,0]);
   group.get(key)[+P.includes(i)]++;
  }
  for(let i of P){
   const [p,c,u,v,a,b,d]=read('D');
   assert(net.valid.includes(c)&&net.valid.includes(u));
   assert.deepEqual([p,v,v,v,a,b,d],[i,w[i],w[c],w[u],act(i),act(c),act(u)]);
   assert.equal(a,b);C.push(c);U.push(u);
  }
  assert.equal(C.filter(k=>!P.includes(k)).length,[...group.values()].reduce((z,[a,b])=>z+Math.min(a,b),0));
  for(let [mode,list] of Object.entries({Z:[],P,C,U})){
   const a=w.slice();
   for(let k of list)net.flip(a,k);
   const expected=[mask(a)];
   for(let j=4;j<8;j++)expected.push(net.run(a,j),net.change(a,age)[q]);
   assert.deepEqual(read(mode),expected);checks++;edits+=list.length;
  }
 }
}
console.log(seed,checks,edits)
