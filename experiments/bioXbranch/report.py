import pandas as pd,numpy as np
a=pd.concat([pd.read_csv(f'x{i}.csv') for i in range(8)])
assert len(a)==240*7*4
assert a[a['mode']<3].groupby(['seed','n'])[['learned','kept','right','full','checks','occupied']].nunique().max().max()==1
a['accuracy']=a.right/a.n
a['acq']=a.learned/a.n
a['coverage']=a.occupied/768
v=a.groupby(['n','mode'])
m=v[['accuracy','acq','full','checks','rules','coverage','gates','depth','hits','adds','merges','drops']].mean()
m['retention']=v.kept.sum()/v.learned.sum()
m.to_csv('summary.csv')
print(m.loc[[16,32]].round(4).to_string())
for n in [16,32]:
 for name in ['accuracy','gates']:
  z=a[a.n==n].pivot(index='seed',columns='mode',values=name)
  for j in [1,3,4,5]:
   d=(z[2]-z[j]).values
   print(n,name,2,j,d.mean().round(5),np.quantile(np.random.default_rng(650).choice(d,(5000,len(d))).mean(1),[.025,.975]).round(5))
b=pd.concat([pd.read_csv(f'diag{i}.csv') for i in range(8)])
assert not (b.impossible & b.extraSuccess).any()
b['unknown']=1-b.impossible-b.extraSuccess
print(b.groupby(b.n>16)[['impossible','extraSuccess','unknown']].sum())
print(b[['impossible','extraSuccess','unknown']].sum())
print(a[a['mode']==2].groupby('n').right.sum())
