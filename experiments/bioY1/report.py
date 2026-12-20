import pandas as pd,numpy as np
def load(p):return pd.concat([pd.read_csv(f'{p}{i}.csv') for i in range(8)],ignore_index=True)
d=load('diag');y=load('y')
assert len(y)==2769 and set(map(tuple,y[['seed','n']].values))==set(map(tuple,d.query('impossible==1')[['seed','n']].values))
y['resolved']=y['first']>0
y['ready']=y.options>0
y['anyTrain']=y.firstTrain>0
y['first16']=y['first'].between(1,16)
y['first128']=y['first'].between(1,128)
y['expected1']=(y[[f'good{i}' for i in range(5)]].sum(axis=1)/y.options).fillna(0)
print(y[['prebad','options','ready','resolved','anyTrain','trainKept','first16','first128','expected1','relax']].agg(['sum','mean']).T)
print(pd.crosstab(y.resolved,y.relax))
print(y.groupby(y.n>16)[['resolved','relax','options','expected1']].mean())
print('independent clusters',y.seed.nunique())
def ci(v):
 z=v.groupby(y.seed).agg(['sum','size']).values
 h=z[np.random.default_rng(8).integers(len(z),size=(5000,len(z)))].sum(1)
 return np.quantile(h[:,0]/h[:,1],[.025,.975]).round(4)
for col in ['resolved','relax','expected1']:print(col,ci(y[col]))
for i in range(5):
 n,g=y[f'n{i}'],y[f'good{i}']
 print(i,n.sum(),g.sum(),(g>0).sum(),(g>0).mean(),(g/n).fillna(0).mean(),ci(g>0))
print('layers',[(y.layer//(2**i)%2).sum() for i in range(4)])
o=load('online')
assert len(o)==2400 and (o.retained<=o.learned).all() and (o.retained<=o.late).all()
o['acc']=o.late/o.n
o['all']=o.late==o.n
v=o.groupby(['n','mode'])
m=v[['acc','learned','late','branches','probes','reuse','all']].mean()
m['keep']=v.retained.sum()/v.learned.sum()
print(m.round(5).to_string())
m.to_csv('summary.csv')
for n in (16,32):
 w=o[o.n==n].pivot(index='seed',columns='mode',values='acc')
 for i,j in [(2,1),(3,1),(4,1),(4,2),(3,2)]:
  u=(w[i]-w[j]).values
  print(n,i,j,round(u.mean(),5),np.quantile(np.random.default_rng(55).choice(u,(5000,len(u))).mean(1),[.025,.975]).round(5))
l=load('local')
assert len(l)==2400
l['acc']=l.late/l.n
l['all']=l.late==l.n
v=l.groupby(['n','mode'])
m=v[['acc','learned','late','branches','probes','reuse','all']].mean()
m['keep']=v.retained.sum()/v.learned.sum()
print(m.round(5).to_string());m.to_csv('local_summary.csv')
for n in (16,32):
 w=l[l.n==n].pivot(index='seed',columns='mode',values='acc')
 for i in [2,3,4,5]:
  u=(w[i]-w[1]).values
  print(n,i,round(u.mean(),5),np.quantile(np.random.default_rng(55).choice(u,(5000,len(u))).mean(1),[.025,.975]).round(5))
