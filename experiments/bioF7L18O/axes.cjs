function recount(collisions,features,predictions){
 const check=x=>{if(!x) throw Error("inconsistent rows")}
 const split=t=>t.trim().split(/\r?\n/).map(x=>x.split(","))
 const y=new Map(),out=new Map(),pairs=new Set()
 for(const [tag,s,h,j,t] of split(features))if(tag=='scene'&&h=='0')y.set(s+'_'+j,t)
 for(const [s,p,j,o] of split(predictions).slice(1))if(+p>=0)out.set([s,p,j].join('_'),o)
 for(const [s,c,i,j,p,a,q,b,u,v] of split(collisions).slice(1))if(c[0]=='M'){
   const key=[s,p,a,b].join('_')
   check(p==q && +a<+b && !pairs.has(key) && y.get(s+'_'+a)==u && y.get(s+'_'+b)==v && u!=v)
   pairs.add(key)
 }
 const rows=['seed,first_collisions,last_collisions,other_collisions,first_same_output,last_same_output']
 let total=0
 for(let s=89030;s<89034;s++){
   let counts=[0,0,0,0,0],n=[0,0]
   for(let p=0;p<32;p++)for(let a=0;a<16;a++)for(let b=a+1;b<16;b++){
     const d=a^b,k=d==2?0:d==1?1:2,hit=pairs.has([s,p,a,b].join('_'))
     if(hit){counts[k]++;total++}
     if(k==2)continue
     n[k]++
     const u=out.get([s,p,a].join('_')),v=out.get([s,p,b].join('_'))
     check(y.get(s+'_'+a)!=y.get(s+'_'+b) && u!==undefined && v!==undefined && (!hit||u==v))
     if(u==v)counts[3+k]++
   }
   check(n[0]==256 && n[1]==256)
   rows.push([s,...counts].join(','))
 }
 check(total==pairs.size)
 return rows.join('\n')+'\n'
}
const fs=require('node:fs')
const input=['collisions.csv','../bioF7L18L/features.csv','../bioF7L18M/predictions.csv'].map(p=>fs.readFileSync(p,'utf8'))
const result=recount(...input)
if(result!==fs.readFileSync('axis_counts.csv','utf8').replace(/\r\n/g,'\n'))throw Error('counts differ')
process.stdout.write(result)
