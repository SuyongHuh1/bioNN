import numpy as np
import itertools as it
import pandas as pd
# row order 00,01,10,11. bits 0,1 invert inputs; bit 2 chooses OR.
def unit(a,b,m):
 x=a^(m&1); y=b^(m>>1&1)
 return (x|y) if (m&4) else (x&y)
def fn(g,s):
 return sum(((g>>(2*unit(a,b,s&7)+unit(a,b,s>>3)))&1)<<(2*a+b) for a,b in it.product(range(2),repeat=2))
if __name__=="__main__":
 rows=[]
 for g in range(16):
  F=np.array([fn(g,s) for s in range(64)])
  S=np.arange(64)
  for target in np.unique(F):
   err=F^target
   starts=S[np.isin(err,[1,2,4,8])]
   if not len(starts):continue
   # train: each tick a uniform row; when wrong, one random proposed change
   for mode in ['stop','blind','one','two','either','shuffled']:
    P=np.eye(64)
    choices=[1<<i for i in range(6)] if mode not in ['two','either'] else [2**i+2**j for i,j in it.combinations(range(6),2)]
    if mode=='either':choices+= [1<<i for i in range(6)]
    for mask in choices:
     t=S^mask
     for r in range(4):
      wrong=(err>>r)&1
      ok=1-((err[t]>>r)&1)
      if mode=='blind':ok=1
      if mode=='stop':ok=0
      if mode=='shuffled':
       ok=sum(1-((err[S^m]>>r)&1) for m in choices)/len(choices)
      p=wrong*ok/(4*len(choices))
      P[S,S]-=p;P[S,t]+=p
    assert P.min()>-1e-12 and np.allclose(P.sum(1),1)
    for ticks in [8,64,256]:
     dist=np.linalg.matrix_power(P,ticks)
     for s in starts:
      changed=err[s];d=dist[s]
      k=min(int(s^z).bit_count() for z in S[err==0])
      fix=d@((err&changed)==0)
      keep=1-d@np.array([int(v&~changed).bit_count() for v in err])/3
      rows.append([g,s,target,k,mode,ticks,fix,keep,d[err==0].sum()])
 df=pd.DataFrame(rows,columns=['output','start','target','distance','mode','ticks','fix','keep','perfect'])
 df.to_csv('raw.csv',index=False)
 for key in [['ticks','mode'],['ticks','distance','mode']]:
  t=df.groupby(key)[['fix','keep','perfect']].mean()
  t.to_csv('summary%d.csv'%len(key));print(t.round(4) if len(key)==2 else t.loc[64].round(4))
 print(df.query("ticks==64 and mode=='one'").distance.value_counts())
