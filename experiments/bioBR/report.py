import pandas as pd,numpy as np
d=pd.concat([pd.read_csv('run%d.csv'%i) for i in range(8)])
assert len(d)==23040 and not d.duplicated(['seed','top','target','mode']).any()
z=d[d.seed<6000].merge(pd.read_csv('vote.csv'),on=['seed','top','target'],validate='1:1')
assert len(z)==5760 and (z.vote_x==z.vote_y).all() and (z.exact_x==z.exact_y).all()
print('BQ reproduced',len(z))
d=d[d.seed>=6000]
m=d.groupby(['top','mode']).mean()
print(m.round(5).to_string());m.to_csv('metrics.csv')
q=d[~d.target.isin([0,15])]
print(q.groupby(['top','mode']).mean()[['blankraw','blankvote']])
ix=np.random.default_rng(725).integers(0,120,(5000,120))
for t in range(3):
 x=d[d.top==t].groupby(['seed','mode']).mean().unstack()
 for label,a in [('attached',x.vote[0]-x.raw[0]),('train',x.vote[2]-x.vote[0]),('control',x.vote[2]-x.raw[1]),('same decoder',x.vote[2]-x.vote[1])]:
  print(t,label,np.round(np.r_[a.mean(),np.quantile(a.values[ix].mean(1),[.025,.975])],4))
