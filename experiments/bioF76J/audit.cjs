"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const core=src.split('function trial(')[0];
const {circuit,N,M,Z,rng,order}=Function(core.replace('return {reset,fast,run,','return {input,votes,reset,fast,run,')+';return {circuit,N,M,Z,rng,order}')();
let net,seed,type,rev,w0,w,ed,rows,r,id,t,checks=0;
function dense(a,j,q,shadow){
 const {inp,out,off,th,input,idx,votes}=net,X=new Uint8Array(25*N);
 let y=0,u=0,score=0;const V=new Int16Array(25*N);
 const source=(off[q]+3*N)%N;
 for(let k=0;k<22;k++){
  const at=(k+3)*N;
  for(let i=0;i<N;i++){
   if(k<10&&inp[i]>=0)X[at+i]=input[j][k][inp[i]];
   else if(k>=4||out[i]<0){
    let sum=0;
    for(let f=i*8;f<i*8+8;f++)sum+=a[f]*(f===q&&shadow?shadow:X)[at+off[f]];
    V[at+i]=sum;X[at+i]=+(sum>=th[i]);
   }
  }
  y+=X[at+(q>>3)]*(2**k);u+=X[at+source]*(2**k);
  if(k>=14)for(let i=0;i<8;i++)score+=(2*X[at+idx[i]]-1)*votes[i]
 }
 return {X,V,score}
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
   const j=rows[t+1]+4,f=dense(w,j,q),o=dense(alt,j,q),c=dense(w,j,q,o.X);
   const g=rng(1e9+512*id+16*(2*r+1)+t+1);for(let i=0;i<q;i++)g();
   const u=g(),scores=[f.score,c.score,c.score];
   const probes=[credit(f,q),credit(c,q,o.X),credit(c,q,o.X,true)];
   const ps=probes.map((p,i)=>((scores[i]>0)==net.label(j,rev))?0:-Math.expm1(-p/16));
   function bits(v){let n=0;for(let i=21;i>=0;i--)n=2*n+v[(i+3)*N+net.off[q]];return n}
   assert.deepEqual([q,alt[q],w[q],bits(f.X),bits(o.X),f.score,o.score,c.score,...probes,...ps,u,...ps.map(p=>+(u/Z<p))],z);
   checks++;
  }
 }
}
console.log(process.argv[2],checks)
function credit(state,line,shadow,cut=false){
 const {X,V}=state,{idx,inp,out,th,off,init}=net;
 const b=new Float32Array(25*N),round=Math.fround;
 for(let i of idx)for(let k=17;k<25;k++)b[k*N+i]=1;
 let p=0;
 function join(x,y){return round(x+round(round(1-x)*y))}
 for(let k=24;k>=3;k--)for(let i=0;i<N;i++){
  const pos=N*k+i,value=b[pos];
  if(value===0||(k<13&&inp[i]>=0)||(k<7&&out[i]>=0))continue;
  const active=X[pos],distance=active?V[pos]-th[i]+1:th[i]-V[pos];
  const influence=delta=>Number(V[pos]+delta>=th[i])!==active?value:round(value/(distance**2))/4;
  for(let l=0;l<8;l++){
   const q=8*i+l,at=k*N+off[q],signal=(shadow&&q===line?shadow:X)[at];
   if(at>=3*N&&(!cut||q!==line))b[at]=join(b[at],influence(signal?-w[q]:w[q]));
   if(q===line&&signal)p=join(p,influence(3*init[q]-2*w[q]));
  }
 }
 return p;
}
