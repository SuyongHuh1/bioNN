"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const core=src.split('function trial(')[0];
const {circuit,N,M,Z,rng,order}=Function(core.replace('return {reset,fast,run,','return {input,votes,reset,fast,run,')+';return {circuit,N,M,Z,rng,order}')();
let net,seed,type,rev,w0,w,ed,rows,r,id,t,checks=0;
function dense(a,j,q,shadow){
 const {inp,out,off,th,input,idx,votes}=net,X=new Uint8Array(25*N);
 let y=0,u=0,score=0;
 const source=(off[q]+3*N)%N;
 for(let k=0;k<22;k++){
  const at=(k+3)*N;
  for(let i=0;i<N;i++){
   if(k<10&&inp[i]>=0)X[at+i]=input[j][k][inp[i]];
   else if(k>=4||out[i]<0){
    let sum=0;
    for(let f=i*8;f<i*8+8;f++)sum+=a[f]*(f===q&&shadow?shadow:X)[at+off[f]];
    X[at+i]=+(sum>=th[i]);
   }
  }
  y+=X[at+(q>>3)]*(2**k);u+=X[at+source]*(2**k);
  if(k>=14)for(let i=0;i<8;i++)score+=(2*X[at+idx[i]]-1)*votes[i]
 }
 return {X,y,u,score}
}
for(let s=+process.argv[2];s<+process.argv[2]+8;s++){
 for(const line of fs.readFileSync(s+'.csv','utf8').trim().split('\n')){
  const [k,...a]=line.split(','),z=a.map(Number);
  if(k=='B'){
   [seed,type,rev]=z;net=circuit(seed,type);w0=net.trainA(rev);id=seed*16+type*2+rev;
   assert.equal(net.mask(w0,rev),z[3])
  }else if(k=='R'){
   r=z[0];rows=order(z[1]).slice(0,32);assert.equal(rows.join(''),a[2])
  }else if(k=='E'){
   [t,...ed]=z;w=w0.slice();
   for(let b=0;b<=Math.min(t,15);b++){
    let j=rows[b]+4,actual=[];
    if((net.run(w,j)>0)!=net.label(j,rev)){
     const p=net.change(w,new Uint8Array(M)),g=rng(1e9+512*id+16*(2*r+1)+b);
     const u=Uint32Array.from({length:M},()=>g());
     for(let q of net.valid)if(u[q]/Z < -Math.expm1(-p[q]/16)){net.flip(w,q);actual.push(q)}
    }
    assert.deepEqual(actual,b===t?ed:[])
   }
  }else if(k=='Q'){
   let q=z[0],alt=w.slice();alt[q]=w0[q];
   let v=[q,(net.off[q]+3*N)%N,Math.ceil(-net.off[q]/N),alt[q],w[q]];
   for(let j=4;j<8;j++){
    let f=dense(w,j,q),o=dense(alt,j,q),c=dense(w,j,q,o.X);
    v.push(f.y,o.y,f.u,o.u,f.score,o.score,c.score)
   }
   assert.deepEqual(v,z);checks++;
  }
 }
}
console.log(process.argv[2],checks)
