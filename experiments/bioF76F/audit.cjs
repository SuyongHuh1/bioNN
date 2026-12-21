"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const {seq,N,M,Z,rng,order,circuit}=Function(src.split('function trial(')[0]+';return {seq,N,M,Z,rng,order,circuit}')();
// Replay with full per-edge draws and dense counterfactuals, independent of cache.
const zip=require('node:zlib');
let cases=0,checks=0;
for(let first=+process.argv[2];first<+process.argv[2]+16;first+=8){
 const lines=zip.gunzipSync(fs.readFileSync('seeds-'+first+'-'+(first+7)+'.csv.gz')).toString().trim().split('\n');
 let net,w0,w,rev,id,rows,r,pre,before,ed;
 function read(w){checks++;return seq(8).map(j=>net.run(w,j))}
 function classify(v){return v.reduce((m,x,j)=>m|(((x>0)==net.label(j,rev))<<j),0)}
 for(let line of lines){
  const [kind,...a]=line.split(','),z=a.map(Number);
  if(kind=='H'){
   const [seed,type,v,m]=z;rev=v;id=16*seed+2*type+rev;
   net=circuit(seed,type);w0=net.trainA(v);assert.equal(classify(read(w0)),m);
  }else if(kind=='R'){
   r=z[0];rows=order(z[1]).slice(0,16);assert.equal(rows.join(''),a[2]);w=w0.slice();net.reset();
  }else if(kind=='T'){
   let [t,m,...list]=z,j=rows[t]+4;
   before=w.slice();ed=list;
   let g=rng(1e9+512*id+16*(2*r+1)+t);
   const u=Uint32Array.from({length:M},()=>g());
   let changed=[];
   if((net.run(w,j)>0)!=net.label(j,rev)){
    const p=net.change(w,new Uint8Array(M));
    for(let q of net.valid)if(u[q]/Z < -Math.expm1(-p[q]/16)){net.flip(w,q);changed.push(q)}
   }
   assert.deepEqual(changed,list);
   if(list.length)assert.equal(classify(read(w)),m);
  }else if(kind=='E'){
   cases++;assert.deepEqual([...read(before),...read(w)],z.slice(2))
  }else{
   assert.equal(kind,'C');const q=z[0],s=before.slice(),d=w.slice();
   s[q]=w[q];d[q]=before[q];assert.deepEqual([...read(s),...read(d)],z.slice(1))
  }
 }
}
console.log(process.argv[2],cases,checks);
