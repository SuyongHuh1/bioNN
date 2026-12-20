import pandas as pd,numpy as np
a=pd.concat([pd.read_csv(f'a{i}.csv') for i in range(8)])
b=pd.concat([pd.read_csv(f'b{i}.csv') for i in range(8)])
assert len(a)==360 and len(b)==80640 and (b.robust<=b.perfect).all()
assert not a[a.top==0][['next','period6','blank24','blank30']].values.any()
assert (b[b.top==0].robust==b[b.top==0].perfect).all()
print(a.groupby('top').mean().round(4).to_string());print('nonzero blank',(a.blank24>0).groupby(a.top).sum())
g=b.groupby(['step','top','size','shuffled'])[['perfect','robust','acc','edits','initial']].mean()
g.to_csv('metrics.csv');print(g.round(4).to_string())
rng=np.random.default_rng(105)
ix=rng.integers(0,120,(5000,120))
def ci(d):
 z=d.values
 return np.round(np.r_[z.mean(),np.quantile(z[ix].mean(1),[.025,.975])],5)
for key in ['words','entropy','sensitivity','blank24']:
 x=a.pivot(index='seed',columns='top',values=key)
 for t in [1,2]: print(key,t,ci(x[t]-x[0]))
for step in (128,512):
 for key in ['perfect','robust']:
  x=b[b.step==step].groupby(['seed','top','size','shuffled'])[key].mean().unstack([1,2,3])
  for t in [0,1,2]:
   print(step,key,t,'vs dag global',ci(x[t,48,0]-x[0,48,0]),'3 vs shuffled',ci(x[t,3,0]-x[t,3,1]),'3 vs 48',ci(x[t,3,0]-x[t,48,0]))
print(b.query('size==48 and step==512').groupby(['top','read']).robust.mean().unstack().round(3).to_string())
