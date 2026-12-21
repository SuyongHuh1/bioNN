"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const core=src.split('function trial(')[0];
// Post hoc lower bound on propagation time, ignoring threshold and activity.
const {circuit,N}=Function(core+';return {circuit,N}')();
const totals=[0,0,0,0,0];
let dist;
for(let i=49000;i<49128;i+=16){
 const f='seeds-'+i+'-'+(i+15)+'.csv.gz';
 for(let line of require('node:zlib').gunzipSync(fs.readFileSync(f)).toString().trim().split('\n')){
  const [k,...a]=line.split(','),v=a.map(Number);
  if(k=='B'&&v[2]==0){
   const {off,idx}=circuit(v[0],v[1]);
   dist=new Int32Array(N).fill(1e6);
   for(let j of idx)dist[j]=0;
   let changed=true;
   while(changed){
    changed=false;
    for(let q=0;q<off.length;q++){
     const s=(off[q]+3*N)%N,z=dist[q>>3]+Math.ceil(-off[q]/N);
     if(dist[s]>z){dist[s]=z;changed=true}
    }
   }
  }else if(k=='Q'){
   const [q,source,d,old,w,...rows]=v;
   for(let j=0;j<4;j++){
    const [, ,s,b,p,o,c]=rows.slice(j*7,j*7+7),bits=s^b;
    if(!bits)continue;
    const tick=31-Math.clz32(bits&-bits)+d;
    if(tick>=22)continue;
    const early=tick+dist[q>>3];
    assert(Number.isFinite(early) && early>tick);
    totals[0]++;if(early<22)totals[1]++;
    if(early>=22)assert.equal(p,c);
    if(p!=c)totals[2]++;
    if((p>0)!=(c>0))totals[3]++;
    if(early<=17)totals[4]++;
   }
  }
 }
}
console.log('return,possible,score,decision,earliest<=17',totals)
