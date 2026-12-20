import pandas as pd, numpy as np
b=pd.read_csv('probe.csv')
assert len(b)==3072
g=['graph','het','delay','t']
b=b.mask(b<0)
s=b.groupby(g).mean().drop(columns='seed')
print(s.round(5).to_string())
s.to_csv('followMeans.csv')
for t,v in b.groupby('t'):
 x=v.pivot(index='seed',columns=['graph','het','delay'],values='lag')
 for d in [(2,1,0),(2,1,1),(1,0,1)]:
  y=x[d]
  for j in [(0,0,1),(3,1,0)]:
   z=y-x[j]
   p=np.random.default_rng(7101).choice(z,(5000,len(z))).mean(1)
   print(t,d,j,np.round([z.mean(),*np.quantile(p,[.025,.975])],5))
print(b.query('t==68').groupby(g).agg(n=('seed','size'),anymod=('modulated',lambda a:(a>0).sum()),anyfar=('farMod',lambda a:(a>0).sum()),more=('history',lambda a:(a>b.loc[a.index,'noise']).sum())).to_string())
