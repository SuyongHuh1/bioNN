"use strict";
const fs=require('node:fs'),assert=require('node:assert');
const src=fs.readFileSync('../bioF76A/run.cjs','utf8').trimEnd()+'\n';
assert.equal(require('node:crypto').createHash('sha256').update(src).digest('hex'),'b6789bf9e3c4a2917bd5f3ba6029993aaf3823d386be1fa7c634522706ecf344');
const core=src.split('function trial(')[0];
const replay=core.slice(core.indexOf(' function run(w,'),core.indexOf(' let ord=seq'))
 .replace('run(w,row,end=22)','replay(w,row,line,shadow,end=22)')
 .replace('const y=w[q]','let y=w[q]')
 .replace('v[at+i]=y;', 'if(i===(line>>3))y+=w[line]*(shadow[at+off[line]]-x[at+off[line]]);v[at+i]=y;');
const model=core
 .replace('function change(w,age){','function change(w,age,line=-1,shadow=null,cut=false){')
 .replace('b=x[p],r=', 'b=(q===line?shadow:x)[p],r=')
 .replace('if(p>=3*N)back[p]', 'if(p>=3*N&&!(cut&&q===line))back[p]')
 .replace('return {reset,fast,run,',replay+'return {replay,reset,fast,run,');
const {seq,N,M,Z,rng,order,circuit}=Function(model+';return {seq,N,M,Z,rng,order,circuit}')();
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
  const alive=new Set(ed),alternatives=[];
  function bits(a,q){let n=0;for(let k=0;k<22;k++)n+=a[(k+3)*N+off[q]]*(2**k);return n}
  for(let h=1;h<=16;h++){
   const k=t+h,j=rows[k]+4,target=label(j,rev);
   const u=rng(1e9+512*id+16*(2*r+1)+k),draw=Uint32Array.from({length:M},()=>u());
   const f=fast(w,j),X=x.slice(),fp=change(w,age).slice();
   const prob=(m,p)=>((m>0)==target)?0:-Math.expm1(-p/16);
   const changes=valid.filter(q=>fp[q]>0&&draw[q]/Z<prob(f,fp[q]));
   const swaps=[];
   log.push(['T',h,j,f,...changes]);
   for(let q of alive){
    assert(w[q]!=w0[q]);const F=bits(X,q);
    flip(w,q);const o=fast(w,j),O=bits(x,q);flip(w,q);
    if(F===O)continue;
    const shadow=x.slice(),c=net.replay(w,j,q,shadow),cp=change(w,age,q,shadow)[q];
    const pf=prob(f,fp[q]),pc=prob(c,cp);
    log.push(['Q',q,F,O,o,c,fp[q],cp,pf,pc,draw[q]]);
    if((draw[q]/Z<pf)!=(draw[q]/Z<pc))swaps.push(q);
   }
   for(let q of changes){flip(w,q);alive.delete(q)}
   for(let q of swaps){let a=w.slice();a[q]=3*init[q]-a[q];alternatives.push({a,q,h})}
  }
  log.push(['Y',mask(w,rev)]);
  for(let {a,q,h} of alternatives){
   reset();const immediate=mask(a,rev);
   for(let k=t+h+1;k<=t+16;k++)update(a,k);
   log.push(['A',h,q,immediate,mask(a,rev)]);
  }
 }
 return log;
}
const first=Number(process.argv[2]);
for(let seed=first;seed<first+8;seed++){
 let lines=[0,5].flatMap(type=>[0,1].flatMap(rev=>simulate(seed,type,rev)));
 fs.writeFileSync(seed+'.csv',lines.map(a=>a.join(',')+'\n').join(''),{flag:'wx'});
}
