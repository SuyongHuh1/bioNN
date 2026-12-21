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

const s=+process.argv[2];let actual=[],shifts=[],live,j,g,draw,f,alts=0;
function runStep(state,b){
 const row=rows[b]+4,score=net.run(state,row),moves=[];
 if((score>0)!=net.label(row,rev)){
  const p=net.change(state,new Uint8Array(M)),rand=rng(1e9+512*id+16*(2*r+1)+b);
  const u=Uint32Array.from({length:M},()=>rand());
  for(let q of net.valid)if(u[q]/Z < -Math.expm1(-p[q]/16))moves.push(q);
 }
 return [score,...moves]
}
const lines=fs.readFileSync(s+'.csv','utf8').trim().split('\n');
let ix=0;
function get(k){let [tag,...z]=lines[ix++].split(',');assert.equal(k,tag);return z.map(Number)}
while(ix<lines.length){
 let z=get('B');[seed,type,rev]=z;net=circuit(seed,type);w0=net.trainA(rev);id=seed*16+type*2+rev;
 assert.equal(net.mask(w0,rev),z[3]);
 for(r=0;r<4;r++){
  const orderLine=get('R');rows=order(orderLine[1]).slice(0,32);
  [t,...ed]=get('E');w=w0.slice();shifts=[];
  for(let b=0;b<=Math.min(t,15);b++)assert.deepEqual(runStep(w,b).slice(1),b==t?ed:[]);
  if(t===16)continue;
  live=new Set(ed);for(let q of ed)net.flip(w,q);
  for(let h=1;h<=16;h++){
   const [score,...moves]=runStep(w,t+h);
   assert.deepEqual(get('T'),[h,rows[t+h]+4,score,...moves]);
   j=rows[t+h]+4;g=rng(1e9+512*id+16*(2*r+1)+t+h);draw=Uint32Array.from({length:M},()=>g());
   const swaps=[];
   for(let q of live){
    const alt=w.slice();alt[q]=w0[q];
    const f=dense(w,j,q),o=dense(alt,j,q);
    function bits(v){let n=0;for(let i=21;i>=0;i--)n=2*n+v[(i+3)*N+net.off[q]];return n}
    const A=bits(f.X),B=bits(o.X);checks++;if(A===B)continue;
    const c=dense(w,j,q,o.X);
    const pf=credit(f,q),px=credit(c,q,o.X);
    const P=(score,x)=>(score>0)==net.label(j,rev)?0:-Math.expm1(-x/16);
    const F=P(score,pf),X=P(c.score,px);
    assert.equal(f.score,score);
    assert.deepEqual(get('Q'),[q,A,B,o.score,c.score,pf,px,F,X,draw[q]]);
    if((draw[q]/Z<F)!=(draw[q]/Z<X))swaps.push(q);
   }
   for(let q of moves){net.flip(w,q);live.delete(q)}
   for(let q of swaps){const alt=w.slice();net.flip(alt,q);shifts.push({alt,q,h})}
  }
  net.reset();assert.deepEqual(get('Y'),[net.mask(w,rev)]);
  for(let {alt,q,h} of shifts){
   net.reset();const start=net.mask(alt,rev);
   for(let b=t+h+1;b<=t+16;b++)for(let m of runStep(alt,b).slice(1))net.flip(alt,m);
   net.reset();assert.deepEqual(get('A'),[h,q,start,net.mask(alt,rev)]);alts++;
  }
 }
}
console.log(seed,checks,alts);
