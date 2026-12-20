import pandas as pd,numpy as np
a=pd.concat([pd.read_csv(f'ac{i}.csv') for i in range(8)])
assert len(a)==110816
g=a.groupby(['L','scope','hold','p'])
m=g[['exact','right','edits','commits','pair','triple','already','initial']].mean()
m.to_csv('mean.csv')
print(m.loc[0].round(3))
print(a.query('scope==0').groupby(['L','p','hold']).exact.mean().unstack([2,1]).round(4))
b=a.query('p==6 and hold==1 and L>0')
print(b.groupby(['L','scope'])[['exact','right','pair','triple','initial']].agg({'exact':'sum','right':'mean','pair':'sum','triple':'sum','initial':'sum'}))
c=b.query('scope==0 and exact==1')
print(pd.crosstab(c.L,c.minlayers))
print(c.groupby('L').required.describe())
print(b.query('scope==0').groupby('L').t.nunique())
def ci(d):
 x=np.random.default_rng(711).choice(d,(5000,len(d))).mean(1)
 return np.round([d.mean(),*np.quantile(x,[.025,.975])],4)
for l,v in a.query('scope==0').groupby('L'):
 t=v.groupby(['t','r','hold','p']).exact.mean().unstack([2,3])
 if l==0:t=t.groupby('t').mean()
 for k in [(1,0),(1,8),(0,6)]+([(1,-1)] if l==0 else []):print(l,k,ci(t[1,6]-t[k]))
x=pd.read_csv('transfer.csv')
print(x.groupby(['L','related','front']).agg(n=('exact','size'),wins=('exact','sum'),info=('feasible','sum')))
for key,v in x.groupby(['L','related']):
 w=v.pivot(index='r',columns='front',values='exact')
 print(key,'trained minus mismatched',ci(w[1]-w[2]))
