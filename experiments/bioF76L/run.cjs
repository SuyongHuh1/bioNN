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
  function bits(a,q){let n=0;for(let k=0;k<22;k++)n+=a[(k+3)*N+off[q]]*(2**k);return n}
  const z=mask(w,rev),pending=new Map();
  log.push(['I',z]);
  function sample(a,j,targets,mode,h){
   const score=fast(a,j),actual=x.slice(),p=change(a,age).slice(),line=[mode,h,score];
   for(let q of targets){
    const A=bits(actual,q);
    flip(a,q);fast(a,j);const O=bits(x,q);flip(a,q);
    line.push(A,p[q]);
    if(A!==O){
     const shadow=x.slice(),c=net.replay(a,j,q,shadow),cp=change(a,age,q,shadow)[q];
     line.push(O,c,cp)
    }else line.push(-1);
   }
   let moved=[];
   if(mode!='Z'&&(score>0)!=label(j,rev)){
    const g=rng(1e9+512*id+16*(2*r+1)+t+h);let last=-1;
    for(let q of valid)if(p[q]>0){
     while(++last<q)g();
     if(g()/Z < -Math.expm1(-p[q]/16)&&(mode!='P'||q!==targets[0]))moved.push(q)
    }
   }
   log.push([...line,...moved]);return moved;
  }
  for(let j=4;j<8;j++)sample(w,j,ed,'Z',j);
  const a=w.slice();reset();
  for(let h=1;h<=16;h++){
   const moved=sample(a,rows[t+h]+4,ed,'F',h);
   for(let q of moved)flip(a,q);
   for(let q of moved)if(ed.includes(q)&&!pending.has(q)){
    let b=a.slice();b[q]=w[q];pending.set(q,{b,h});
   }
  }
  log.push(['Y',mask(a,rev),pending.size]);
  for(let [q,{b,h}] of pending){
   log.push(['L',q,h]);reset();
   for(let k=h+1;k<=16;k++){
    const moved=sample(b,rows[t+k]+4,[q],'P',k);
    for(let f of moved)flip(b,f)
   }
   assert.equal(b[q],w[q]);log.push(['Y',mask(b,rev)])
  }
 }
 return log;
}
const first=Number(process.argv[2]);
for(let seed=first;seed<first+8;seed++){
 let lines=[0,5].flatMap(type=>[0,1].flatMap(rev=>simulate(seed,type,rev)));
 fs.writeFileSync(seed+'.csv',lines.map(a=>a.join(',')+'\n').join(''),{flag:'wx'});
}
