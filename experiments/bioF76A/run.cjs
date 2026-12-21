"use strict";
const seq=n=>Array.from({length:n},(_,i)=>i),N=512,M=4096,F=Math.fround,Z=4294967296;
function assert(v){if(!v)throw Error('invariant')}
function rng(seed){
 const a=new Uint32Array(624);a[0]=seed;
 for(let i=1;i<624;i++)a[i]=Math.imul(1812433253,a[i-1]^(a[i-1]>>>30))+i;
 let p=0;
 function next(){
  const u=(a[p]&0x80000000)|(a[(p+1)%624]&0x7fffffff);
  let y=a[p]=a[(p+397)%624]^(u>>>1)^((u&1)?0x9908b0df:0);
  p=(p+1)%624;y^=y>>>11;y^=(y<<7)&0x9d2c5680;y^=(y<<15)&0xefc60000;
  return (y^(y>>>18))>>>0;
 }
 next.pick=n=>{let x;do{x=n*next()}while((x>>>0)<Z%n);return Math.floor(x/Z)};
 next.shuffle=b=>{
  const swap=(i,j)=>{let x=b[i];b[i]=b[j];b[j]=x};
  if(b.length<2)return b;
  let i=1;if(!(b.length%2))swap(i++,next.pick(2));
  for(;i<b.length;i+=2){let u=next.pick((i+1)*(i+2));swap(i,Math.floor(u/(i+2)));swap(i+1,u%(i+2))}
  return b;
 };return next;
}
function order(s){let g=rng(s+2222);return seq(32).flatMap(()=>g.shuffle(seq(4)))}
function circuit(seed,type){
 let g=rng(seed+77890),h=rng(seed+93200),gen=rng(seed+180000),dl=rng(seed+851000),u=rng(seed+71923),wire=rng(1500000+seed);
 const perm=[],th=new Float32Array(N),sign=new Int8Array(N),src=new Int32Array(M),off=new Int32Array(M),inp=new Int8Array(N).fill(-1),out=new Int8Array(N).fill(-1);
 for(let i=0;i<N;i+=16){perm.push(...g.shuffle(seq(16).map(j=>i+j)));th.set(h.shuffle(seq(16).map(j=>j<8?1.5:3.5)),i)}
 for(let i=0;i<N;i++){
  sign[perm[i]]=i%16<2?-1:1;if(i<16&&!(i%2))inp[i]=i/2;
  let a=[];for(let j=0;j<N;j++)if(i!=j&&Math.min(Math.abs(i-j),N-Math.abs(i-j))<=16)a.push(j);
  for(let k=0;k<8;k++){
   let j=k+gen()%(32-k);[a[k],a[j]]=[a[j],a[k]];
   let q=i*8+k;src[q]=a[k];off[q]=-(1+dl()%3)*N;
   if(type){
    let v;
    do{v=k==7?wire()%N:(N+((i>>4)-(k>=4?1:0))*16+wire()%32)%N}
    while((k==7&&Math.min(Math.abs(v-i),N-Math.abs(v-i))<=16)||v==i||src.subarray(i*8,q).includes(v));
    src[q]=v
   }
   off[q]+=src[q]
  }
 }
 const pat=[[],[]],dot=(a,b)=>a.reduce((x,y,i)=>x+y*b[i],0);
 for(let k=0;k<2;k++)for(let t=0;t<2;t++){
  let a=seq(8).map(i=>i%2);do{u.shuffle(a)}while(t&&dot(a,pat[0][k])!=2);pat[t][k]=a;
 }
 const alt=[],ag=rng(seed+578654);
 for(let t=0;t<2;t++){let b=pat[t][0].slice();do{ag.shuffle(b)}while(dot(b,pat[t][0])!=2);alt.push(b)}
 function dist(back){
  let d=seq(N).map(i=>(back?out:inp)[i]>=0?0:999),go=true;
  while(go){go=false;for(let q=0;q<M;q++){
   let i=back?src[q]:q>>3,j=back?q>>3:src[q];if(d[i]>1+d[j]){d[i]=1+d[j];go=true}
  }}return d
 }
 let depth=dist(false),idx=rng(seed+980000).shuffle(seq(N).filter(i=>depth[i]==4)).slice(0,8);assert(idx.length==8);
 idx.forEach((v,i)=>out[v]=i);
 const d=dist(true),valid=seq(M).filter(q=>inp[q>>3]<0&&d[q>>3]>=3&&d[q>>3]<999),ok=new Int8Array(N);
 for(let q of valid)ok[q>>3]=1;
 const x=new Int8Array(31*N),v=new Int8Array(31*N),init=new Int8Array(Array.from(src,i=>sign[i])),votes=idx.map((i,j)=>1-2*pat[0][1][j]);
 const input=seq(8).map(j=>seq(10).map(t=>Array.from({length:8},(_,i)=>(j>=4?alt[+(t<4)]:pat[+(t<4)][0])[i]^(t<4?(j>>1)&1:j&1))));
 function run(w,row,end=22){
  for(let t=0,at=3*N;t<end;t++,at+=N){
   for(let i=0,q=0;i<N;i++,q+=8){
    const y=w[q]*x[at+off[q]]+w[q+1]*x[at+off[q+1]]+w[q+2]*x[at+off[q+2]]+w[q+3]*x[at+off[q+3]]+
     w[q+4]*x[at+off[q+4]]+w[q+5]*x[at+off[q+5]]+w[q+6]*x[at+off[q+6]]+w[q+7]*x[at+off[q+7]];
    v[at+i]=y;x[at+i]=+(y>=th[i])
   }
   if(t<10)for(let i=0;i<8;i++)x[at+2*i]=input[row][t][i];
   if(t<4)for(let i=0;i<8;i++)x[at+idx[i]]=0;
  }
  let s=0;for(let t=17;t<25;t++)for(let i=0;i<8;i++)s+=(2*x[t*N+idx[i]]-1)*votes[i];return s
 }
 let ord=seq(4),tune=rng(seed+88800);
 for(let b=0;b<8;b++)for(let a of tune.shuffle(ord)){
  run(init,a,28);for(let i=0;i<N;i++)if(inp[i]<0){
   let k=0;for(let t=7;t<31;t++)k+=x[t*N+i];th[i]=Math.max(1,Math.min(6,F(th[i]+.5*F(F(k/24)-F(.15)))))
  }
 }
 for(let i=0;i<N;i++)th[i]=Math.ceil(th[i]);

// Cache a trajectory per input. A changed edge adds delta times the old
// presynaptic spike. Changed spikes then propagate with the new weights.
const cache=seq(8).map(()=>null),edges=seq(N).map(()=>[]);
for(let q=0;q<M;q++)edges[src[q]].push(q);
const marks=new Uint8Array(25*N),todo=seq(25).map(()=>[]),changes=seq(8).map(()=>new Set());
const outs=new Int8Array(N);
idx.forEach((i,j)=>outs[i]=2*votes[j]);
function dirty(q){for(let j=0;j<8;j++)changes[j].add(q)}
function reset(){cache.fill(null);for(let c of changes)c.clear()}
function fast(w,row){
 const c=cache[row],list=changes[row];
 if(!c||list.size>65){
  const sum=run(w,row);cache[row]={x:x.slice(),v:v.slice(),w:w.slice(),sum};list.clear();return sum
 }
 const X=c.x,V=c.v;
 if(list.size){
  for(const q of list){
   let dw=w[q]-c.w[q];if(!dw)continue;c.w[q]=w[q];
   for(let t=3;t<25;t++){
    if(!X[t*N+off[q]])continue;
    const p=t*N+(q>>3);V[p]+=dw;
    if(!marks[p]){marks[p]=1;todo[t].push(p)}
   }
  }
  list.clear();
  for(let t=3;t<25;t++){
   for(let p of todo[t]){
    marks[p]=0;const i=p%N;
    if((t<13&&inp[i]>=0)||(t<7&&out[i]>=0))continue;
    const dx=+(V[p]>=th[i])-X[p];if(!dx)continue;
    X[p]+=dx;if(t>=17)c.sum+=dx*outs[i];
    for(let q of edges[i]){
     const pos=p-off[q]+(q>>3);if(pos>=25*N)continue;
     V[pos]+=w[q]*dx;if(!marks[pos]){marks[pos]=1;todo[pos>>9].push(pos)}
    }
   }todo[t].length=0;
  }
 }
 x.set(X);v.set(V);return c.sum
}
 const back=new Float32Array(25*N),probe=new Float32Array(M);
 const merge=(a,b)=>F(a+F(F(1-a)*b));
 function change(w,age){
  probe.fill(0);back.fill(0);
  for(let j of idx)for(let t=17;t<25;t++)back[t*N+j]=1;
  for(let t=21;t>=0;t--)for(let i=0,at=(t+3)*N;i<N;i++){
   const a=back[at+i];if(!a||(t<10&&inp[i]>=0)||(t<4&&out[i]>=0))continue;
   const y=x[at+i],z=v[at+i],h=th[i],m=y?z-h:h-1-z,soft=F(a/((1+m)*(1+m)))*.25;
   for(let q=i*8;q<i*8+8;q++){
    const p=at+off[q],b=x[p],r=+(z+(1-2*b)*w[q]>=h)!=y?a:soft;
    if(p>=3*N)back[p]=merge(back[p],r);
    if(!b||!ok[i]||age[q])continue;
    const u=+(z+3*init[q]-2*w[q]>=h)!=y?a:soft;
    probe[q]=merge(probe[q],u)
   }
  }
  return probe
 }
 function flip(w,q){dirty(q);w[q]=3*init[q]-w[q]}
 function active(q){for(let t=3;t<25;t++)if(x[t*N+off[q]])return true;return false}
 function step(w,age,r,good){
  if(good)return [];
  change(w,age);let a=[];
  for(let q of valid)if(probe[q]>0&&r()/Z < -Math.expm1(-probe[q]/16)){flip(w,q);a.push(q)}
  return a
 }
 function label(row,rev){return (row>=4?seed%2:rev)^((row>>1)&1)^(row&1)}
 function mask(w,rev){let m=0;for(let j=0;j<8;j++)m|=((fast(w,j)>0)==label(j,rev))<<j;return m}
 function trainA(rev){reset();let w=init.slice(),age=new Int8Array(M),r=rng(seed+6666);for(let j of order(seed))step(w,age,r,(fast(w,j)>0)==label(j,rev));return w}
 return {reset,fast,run,change,step,trainA,init,mask,label,valid,flip,active,x,v,off,th,inp,out,idx}
}


function trial(seed,extra=false,types=[0,5]){
 let records=[];
 for(let type of types){
 const net=circuit(seed,type),{fast,run,step,valid,flip,active,label,x,v,off,th,inp,out,init,mask}=net;
 for(let rev of [0,1]){
 let w=net.trainA(rev),age=new Uint8Array(M),pr=rng(seed+106666),diag=rng(seed*101+type*5+rev),pert=rng(seed*32+type*2+rev+8800000);
 const taken=new Set(),events=seq(129).map(()=>[]),correct=new Int8Array(129);
 let j=0,pending=[];records.push(['H',seed,type,rev,mask(w,rev)]);
 for(let rr of order(seed+100000)){
  j++;
  let row=rr+4,good=(fast(w,row)>0)==label(row,rev);
  for(let h=Math.max(1,j-4);h<j;h++){
   let bit=1<<(j-h-1);if(good)correct[h]|=bit;
   for(let o of events[h]){
    if(o.stop)continue;const q=o.q;
    if(o.w!=w[q]){o.stop=true;continue}
    for(let t=3;t<25;t++)if(x[t*N+off[q]]){
     o.arr|=bit;const i=q>>3,p=t*N+i;if(+(v[p]+3*init[q]-2*w[q]>=th[i])!=x[p])o.f|=bit
    }
   }
  }
  if(j>=5&&events[j-4].length>=2){
   const ok=correct[j-4],obs=events[j-4],pc=a=>a.toString(2).split('1').length-1;
   for(let mode=0;mode<3;mode++){
    let sets={};for(let o of obs)if(!o.stop){
     let f=pc(o.f),g=pc(o.f&ok);
     if(!mode&&g)(sets[o.arr]??=[[],[]])[+(g==1)].push(o.q);
     if(mode==1&&f)(sets[f*16+o.arr]??=[[],[]])[+(2*g<=f)].push(o.q);
     if(mode==2&&pc(o.arr&ok)>=2){let s=sets[0]??=[[],[]];if(g>=2)s[0].push(o.q);s[1].push(o.q)}
    }
    let l=[],r=[];for(let [a,b] of Object.values(sets)){
     if(mode==2&&a.length==b.length)continue;
     let k=Math.min(a.length,b.length);l.push(...diag.shuffle(a).slice(0,k));r.push(...diag.shuffle(b).slice(0,k))
    }
    if(!l.length)continue;diag.pick(l.length);
    if(mode||l.length<2)continue;
    let block=(j-1)>>5;
    const apply=list=>{for(let q of list)flip(w,q)};
    const check=list=>{apply(list);let m=mask(w,rev);apply(list);return m};
    let a=check(r),b=check(l);records.push(['C',j,l.length,a,b]);if(a!=b||taken.has(block))continue;
    taken.add(block);
    const pool=valid.filter(q=>!l.includes(q)&&!r.includes(q));
    let meta=['P',j,pool.length,a];
    for(let y=0;y<8;y++){
     apply(r);let left=fast(w,y),X=x.slice();apply(r);
     apply(l);let right=fast(w,y);apply(l);
     let hidden=0,all=0,end=0;
     for(let p=3*N;p<25*N;p++)if(X[p]!=x[p]){
      if(inp[p%N]<0&&out[p%N]<0)hidden++;
      if(out[p%N]>=0){all++;end+=p>=17*N}
     }
     meta.push(left,right,hidden,all,end);
    }
    records.push(meta);
    let weights=[];
    if(extra){
     let wrong=seq(4).filter(i=>!(a&(16<<i))),target=wrong.length?wrong[pert.pick(wrong.length)]:-1;
     if(target>=0){
      const sense=list=>{apply(list);fast(w,target+4);let t=net.change(w,age).slice();apply(list);return t};
      let L=sense(r),R=sense(l);
      for(let q of pool)if(!age[q]&&L[q]>0&&R[q]>0)weights.push([Math.sqrt(L[q]*R[q]),q])
     }
     records.push(['G',j,target,weights.length]);if(weights.length<4)continue;
    }
    for(let it=0;it<(extra?24:12);it++){
     const p=!extra?pool:it%2?weights.map(a=>a[1]):weights.map(([u,q])=>[-Math.log((pert()+.5)/Z)/u,q]).sort((a,b)=>a[0]-b[0]).map(a=>a[1]);
     let rec=['D',j,it];
     for(let i=0;i<4;i++){
      let k=i+pert.pick(p.length-i);if(!extra||it%2)[p[i],p[k]]=[p[k],p[i]];rec.push(p[i],w[p[i]])
     }
     for(let set of [[p[0]],[p[1]],[p[2]],[p[3]],p.slice(0,4)]){
      apply(set);rec.push(check(r),check(l));apply(set)
     }records.push(rec)
    }
   }
   fast(w,row)
  }
  const add=step(w,age,pr,good);
  pending=pending.filter(q=>{if(good&&active(q)){age[q]=0;return false}if(!--age[q]){flip(w,q);return false}return true});
  for(let q of add){age[q]=4;pending.push(q);events[j].push({q,w:w[q],arr:0,f:0,stop:false})}
 }
 }
 }
 return records
}


function neutral(seed){
 const records=[];
 for(let type of [0,5]){
  const net=circuit(seed,type),{mask,trainA,step,fast,change,flip,label,reset,valid}=net;
  for(let rev of [0,1]){
   let w0=trainA(rev),base=mask(w0,rev),id=seed*16+type*2+rev;
   records.push(['H',seed,type,rev,base]);
   const wrong=rng(id+100).shuffle(seq(4).filter(i=>!(base&(16<<i))).map(i=>i+4));
   if(!wrong.length)continue;
   const age=new Uint8Array(M),present=order(seed+100000).slice(0,16);
   function evaluate(arm,state){
    const w=state.slice();reset();assert(mask(w,rev)==base);
    let path=[],count=0;
    for(let t=0;t<16;t++){
     const j=present[t]+4,ok=(fast(w,j)>0)==label(j,rev);
     const add=step(w,age,rng(id*32+765000+t),ok);
     count+=add.length;
     path.push(add.length?mask(w,rev):path.length?path[path.length-1]:base);
    }
    records.push(['E',arm,count,...path]);
   }
   evaluate('I',w0);
   for(let arm of ['T','U']){
    let w=w0.slice(),used=new Set(),draw=rng(id+600000),snapshots=[];reset();
    for(let t=0;t<32&&used.size<8;t++){
     let j=wrong[t%wrong.length];assert((fast(w,j)>0)!=label(j,rev));
     let p=change(w,age),sum=0,items=[];
     for(let q of valid)if(p[q]>0&&!used.has(q)){
      sum+=arm=='T'?p[q]:1;items.push(q)
     }
     if(!items.length){records.push(['D',arm,t,j,-1,base]);continue}
     let u=draw()/Z*sum,q=items[items.length-1];
     for(let f of items)if((u-=arm=='T'?p[f]:1)<0){q=f;break}
     flip(w,q);let result=mask(w,rev);
     records.push(['D',arm,t,j,q,result]);
     if(result==base){
      used.add(q);if(used.size==1||used.size==8)snapshots.push([arm+used.size,w.slice()])
     }else flip(w,q)
    }
    for(let [name,state] of snapshots)evaluate(name,state);
   }
  }
 }
 return records;
}


const avg=x=>x.reduce((a,b)=>a+b,0)/x.length,pc=a=>a.toString(2).split('1').length-1;
function summarize(records){
 const tbl={},coverage={},counts={},samples=[];
 function inc(name,n=1){coverage[name]=(coverage[name]||0)+n}
 function put(name,id,x,y){
  let s=id.split('/')[0];(((tbl[name]??={})[s]??={})[id]??=[]).push([x,y]);
 }
 for(let data of records){
  let key,base,rows,t,step,draws,extra=false,arm,learn,attempts,accept,seed;
  function outcome(){
   let ids=['I','T1','T8','U1','U8'];
   if(!learn.T8||!learn.U8)return;
   inc('B.complete');
   if(pc(base&15)>=3)inc('B.high');
   let path=learn.I.path;
   for(let n of ids){
    const e=learn[n],f=e.path[15],ok=e.path.every(m=>m%16===base%16),gain=pc(f>>4)-pc(base>>4);
    Object.assign(e,{J:pc(f)/8,success:+(ok&&gain>0),stable:+ok,gain:+(gain>0),loss:+(gain<0),endDifferent:+(f!=path[15]),anyDifferent:+e.path.some((m,i)=>m!=path[i]),A:pc(f%16)/4,B:pc(f>>4)/4});
    inc('B.'+n+'.success',e.success);
    for(let k of ['J','success','stable','gain','loss','endDifferent','anyDifferent','A','B','writes']){
     put('B.'+n+'.'+k,key,e[k],0);
     if(n=='T8'&&pc(base%16)>=3)put('B.high.'+k,key,e[k],learn.I[k])
    }
   }
   for(let n of ['I','U8','T1'])for(let k of ['J','success','A','B','stable','gain'])put('B.T8-'+n+'.'+k,key,learn.T8[k],learn[n][k]);
  }
  function evaluate(){
   let prefix=extra?'X':'A';
   for(let mode of ['one','four']){
    let g={},both=[];
    const add=(name,l,r)=>{(g[name]??=[]).push([l,r])};
    for(let i=0;i<8;i++){
     let [a,b,h,o,last]=rows[i],x=Math.abs(a-1),y=Math.abs(b-1);
     let target=i==t+4,good=base>>i&1;
     for(let u=0;u<=(extra?1:0);u++){
      let pairs=draws.filter((_,j)=>!extra||j%2==u).flatMap(p=>mode=='four'?[p[4]]:p.slice(0,4));
      let ll=pairs.map(p=>+(!(((p[0]^base)>>i)&1))),rr=pairs.map(p=>+(!(((p[1]^base)>>i)&1)));
      let L=avg(x>y?ll:rr),R=avg(x>y?rr:ll),tag=u?'U':'';
      if(x!=y){
       if(i<4&&good)add(tag+'H1',L,R);
       if(i>=4&&!good&&(!extra||target))add(tag+'H2',L,R);
      }else{
       let disagree=avg(ll.map((l,j)=>+(l!=rr[j])));
       add(tag+'tie',disagree,0);
       if(!o)add(tag+'equalOutput',disagree,0);
       add(tag+(h?'hidden':'same'),disagree,0)
      }
      if(extra&&target){
       let masks=pairs.flat();
       both.push([avg(masks.map(m=>m>>i&1)),avg(masks.map(m=>+(m%16==base%16&&(m>>i&1)))),avg(masks.map(m=>+(m%16!=base%16))),avg(masks.map(m=>+(m%16==base%16&&pc(m>>4)>pc(base>>4))))])
      }
     }
    }
    if(extra)for(let [i,n] of ['repair','joint','damage','net'].entries())add(n,both[0][i],both[1][i]);
    if(g.hidden&&g.same)add('H3',avg(g.hidden.map(q=>q[0])),avg(g.same.map(q=>q[0])));
    if(!extra){
     let Arows=seq(4).filter(i=>base>>i&1);
     if(Arows.length){
      let m=[0,1].map(j=>Math.min(...Arows.map(i=>Math.abs(rows[i][j]-1))));
      if(m[0]!=m[1]){
       let pairs=draws.flatMap(p=>mode=='four'?[p[4]]:p.slice(0,4));
       let perf=m.map((_,j)=>avg(pairs.map(p=>+(p[j]%16==base%16&&pc(p[j]>>4)>pc(base>>4)))));
       if(m[0]<m[1])perf.reverse();add('wholeJoint',...perf)
      }
     }
    }
    for(let [name,p] of Object.entries(g))put([prefix,mode,name].join('.'),key,avg(p.map(q=>q[0])),avg(p.map(q=>q[1])))
   }
  }
  for(let rec of data){
   let [tag,...v]=rec;
   if(tag=='H'){
    if(learn)outcome();
    seed=v[0];key=v.slice(0,3).join('/');extra=seed>=41000;
    if(seed>=42000){learn={};base=v[3];inc('B.conditions');if(base<240)inc('B.eligible')}
    else inc(extra?'X.conditions':'A.conditions');
   }else if(learn){
    if(tag=='D'){inc('B.tries'+v[0]);if(v[3]>=0&&v[4]==base)inc('B.accept'+v[0])}
    if(tag=='E'){learn[v[0]]={writes:v[1],path:v.slice(2)};inc('B.n'+v[0])}
   }else if(tag=='C'){
    inc(extra?'X.R':'A.R');if(v[2]==v[3])inc(extra?'X.equal':'A.equal')
   }else if(tag=='P'){
    step=v[0];base=v[2];rows=seq(8).map(i=>v.slice(3+i*5,8+i*5));draws=[];inc(extra?'X.pairs':'A.pairs')
   }else if(tag=='G'){
    t=v[1];inc(t<0?'X.noWrong':v[2]<4?'X.small':'X.valid')
   }else if(tag=='D'){
    assert(v[0]==step&&v[1]==draws.length&&new Set([v[2],v[4],v[6],v[8]]).size==4);
    const p=seq(5).map(i=>v.slice(10+i*2,12+i*2));
    if(!extra)for(let j=0;j<2;j++){
     let any=0;for(let r of p.slice(0,4))any|=r[j]^base;
     inc('A.comboOnly',pc((p[4][j]^base)&~any));inc('A.soloOnly',pc(any&~(p[4][j]^base)))
    }
    draws.push(p);if(draws.length==(extra?24:12))evaluate()
   }
  }
  if(learn)outcome();
 }
 let lines=[['test','pairs','conditions','seeds','left','right','diff','lo','hi']];
 for(let n of Object.keys(tbl).sort()){
  let k=0,c=0;
  let scores=Object.values(tbl[n]).map(g=>{
   const vals=Object.values(g);c+=vals.length;k+=vals.reduce((a,x)=>a+x.length,0);
   return [0,1].map(i=>avg(vals.map(v=>avg(v.map(p=>p[i])))))
  });
  let a=scores.map(p=>p[0]),b=scores.map(p=>p[1]),v=a.map((x,i)=>x-b[i]),m=avg(v),e=3.2*Math.sqrt(avg(v.map(x=>(x-m)**2))/(v.length-1));
  lines.push([n,k,c,v.length,avg(a),avg(b),m,m-e,m+e])
 }
 return {lines,coverage}
}


function verifyA(data,results,prior){
 const measures={};
 let example=false;
 for(const seed of data){
  let key,m,scores,correct,extra,rows=[],target,start;
  for(let rec of seed){
   const [kind,...v]=rec;
   if(kind=='H'){key=v.slice(0,3);extra=v[0]>=41000}
   if(kind=='P'){
    m=v[2];start=v[0];scores=seq(8).map(i=>v.slice(5*i+3,5*i+6));rows=[];
    for(let i=0;i<8;i++){
     const y=(i>=4?key[0]%2:key[2])^((i>>1)&1)^(i&1);
     assert(scores[i].slice(0,2).every(s=>((s>0)==y)==((m>>i)&1)))
    }
   }
   if(kind=='G')target=v[1]+4;
   if(kind!='D')continue;
   if(key.join()==='40023,5,1'&&start==64&&v[1]==5){
    assert(m===157&&v[2]==400&&v[10]==29&&v[11]==157&&scores[7].join()==='2,2,139');example=true
   }
   if(extra&&v[1]%2)continue;
   rows.push(v.slice(-10));if(rows.length!==12)continue;
   for(let mode of ['one','four']){
    const samples=mode=='one'?rows.flatMap(x=>seq(4).map(i=>x.slice(2*i,2*i+2))):rows.map(x=>x.slice(-2));
    let stats={H1:[],H2:[],hidden:[],same:[]};
    for(let i=0;i<8;i++){
     let [x,y,d]=scores[i],good=m>>i&1;
     if(x===y){stats[d?'hidden':'same'].push(samples.filter(([a,b])=>((a^b)>>i)&1).length/samples.length);continue}
     let group=i<4&&good?'H1':i>=4&&!good&&(!extra||i==target)?'H2':null;
     if(!group)continue;
     let changed=[0,0];
     for(let p of samples)for(let k=0;k<2;k++)changed[k]+=((p[k]^m)>>i)&1;
     stats[group].push(Math.sign(Math.abs(x-1)-Math.abs(y-1))*(changed[1]-changed[0])/samples.length)
    }
    if(!extra&&stats.hidden.length&&stats.same.length)stats.H3=[avg(stats.hidden)-avg(stats.same)];
    for(let h of ['H1','H2','H3'])if(stats[h]?.length){
     let id=(extra?'X':'A')+'.'+mode+'.'+h;
     (((measures[id]??={})[key[0]]??={})[key.join()]??=[]).push(avg(stats[h]))
    }
   }
  }
 }
 assert(example);
 for(let [name,o] of Object.entries(measures)){
  const v=Object.values(o).map(t=>avg(Object.values(t).map(avg))),m=avg(v);
  const r=results.lines.find(l=>l[0]==name);
  assert(v.length===r[3]&&Math.abs(m-r[6])<1e-12)
 }
 assert(Object.keys(measures).length==10);
 return prior.trim().split('\n').slice(1).map(row=>{
  let [mode,h,k,c,n,nn,...v]=row.split(',');
  let r=results.lines.find(l=>l[0]=='A.'+(mode=='single'?'one':'four')+'.'+h);
  return [mode,h,r[1]==k&&r[2]==c&&r[3]==n&&r.slice(4).every((x,j)=>Math.abs(100*x-v[j])<1e-7)]
 })
}
function verifyB(data,results){
 const details=[],sets={};let checked=0;
 for(let seed of data){
  let id,b,edits,nn,states;
  function finish(){
   if(!id||!states.U8||!states.T8)return;
   let diffs=[];
   for(let n of ['I','U8','T1']){
    let z=[states.T8,states[n]].map(x=>[pc(x[15])/8,+(x.every(a=>(a&15)==(b&15))&&pc(x[15]>>4)>pc(b>>4))]);
    for(let i=0;i<2;i++)diffs.push(z[0][i]-z[1][i])
   }
   (sets[id[0]]??=[]).push(diffs);checked++;
   details.push([...id,b,...['I','T1','T8','U1','U8'].map(n=>states[n][15])]);
  }
  for(let [tag,...x] of seed){
   if(tag=='H'){
    finish();id=x.slice(0,3);b=x[3];states={};edits={T:new Set(),U:new Set()};nn={T:0,U:0};
   }else if(tag=='D'){
    let [arm,j,r,q,after]=x;
    assert(j===nn[arm]++&&!(b&(1<<r))&&!edits[arm].has(q));
    if(after==b&&q>=0)edits[arm].add(q)
   }else{
    let [name,w,...path]=x;
    assert(path.length===16&&(!w?path.every(y=>y===b):true));
    if(name!='I')assert(edits[name[0]].size>=+name[1]);states[name]=path
   }
  }finish()
 }
 for(let j=0;j<6;j++){
  let name='B.T8-'+['I','U8','T1'][j>>1]+'.'+(j%2?'success':'J');
  let r=results.lines.find(q=>q[0]==name),v=Object.values(sets).map(y=>avg(y.map(z=>z[j])));
  assert(r[1]==checked&&r[3]==v.length&&Math.abs(r[6]-avg(v))<1e-12)
 }
 return details
}



function postB(data){
 let summary={},details=[['seed','type','rev','initial','I','T1','T8','U1','U8','better_rows','worse_rows','I_success','T8_success']];
 for(let seed of data){
  let id,b,paths;
  function finish(){
   if(!id||!paths.T8||!paths.U8)return;
   const success=n=>+(paths[n].every(v=>v%16===b%16)&&pc(paths[n][15]>>4)>pc(b>>4));
   const [i,t1,t8,u1,u8]=['I','T1','T8','U1','U8'].map(n=>paths[n][15]);
   let change=pc(t8)-pc(i);
   for(let label of ['all',pc(b%16)>=3?'high':'low']){
    const a=summary[label]??={};
    for(let k of ['n',i==t8?'identical':change>0?'better':change<0?'worse':'differentTie','success'+success('I')+success('T8')])a[k]=(a[k]||0)+1
   }
   details.push([...id,b,i,t1,t8,u1,u8,pc(t8&~i),pc(i&~t8),success('I'),success('T8')])
  }
  for(let [tag,...v] of seed){
   if(tag=='H'){finish();id=v.slice(0,3);b=v[3];paths={}}
   if(tag=='E')paths[v[0]]=v.slice(2)
  }
  finish()
 }
 return {summary,details}
}

const fs=require('node:fs'),path=require('node:path');
const root=__dirname;
function write(file,s){fs.writeFileSync(file,s,{flag:'wx'})}
function raw(s,data){
 return data.map(r=>r.join(',')).join('\n')+'\n'
}
function parse(src){
 let records=[];
 for(let line of src.trim().split('\n')){
  let [tag,...fields]=line.split(',');
  if(tag=='H'&&fields[1]=='0'&&fields[2]=='0')records.push([]);
  records.at(-1).push([tag,...fields.map(v=>isNaN(+v)?v:+v)])
 }
 return records;
}
if(require.main===module){
 let cmd=process.argv[2];
 if(cmd==='run'){
  let lo=Number(process.argv[3]),hi=Number(process.argv[4]||lo);
  for(let s=lo;s<=hi;s++){
   assert((s>=40000&&s<40128)||(s>=41000&&s<41128)||(s>=42000&&s<42064));
   let data=s>=42000?neutral(s):trial(s,s>=41000);
   process.stdout.write(raw(s,data))
  }
 }else if(cmd==='check'){
  for(let part of ['A','B']){
   let dir=part=='A'?root:path.resolve(root,'../bioF76B');
   let files=fs.readdirSync(dir).filter(n=>n.startsWith('seeds-')).sort();
   let all=files.flatMap(n=>parse(fs.readFileSync(path.join(dir,n),'utf8')));
   assert(all.length==(part=='A'?256:64));
   let result=summarize(all);
   console.log(part,JSON.stringify(result.coverage));
   if(part=='A')console.log(verifyA(all,result,fs.readFileSync(path.join(root,'effects-observed.csv'),'utf8')));
   else {console.log('complete',verifyB(all,result).length);assert(raw(null,postB(all).details)===fs.readFileSync(path.join(dir,'transitions.csv'),'utf8'))}
   let ref=fs.readFileSync(path.join(dir,'results.csv'),'utf8').trim().split('\n').slice(1);
   assert(result.lines.length===ref.length+1);
   ref.forEach((line,i)=>line.split(',').forEach((x,j)=>assert(j===0?x===result.lines[i+1][j]:Math.abs(+x-result.lines[i+1][j])<1e-10)));
   console.log('Summary verified')
  }
 }else throw Error('run FIRST [LAST] or check')
}
