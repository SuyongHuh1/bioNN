import pandas as pd
a=pd.read_csv('r2.csv').query('harm>0').copy()
m=['random','joint','shift','half','enabled','global']
for col in m:a[col]=1-(1-a[col])**8
a['range']=pd.cut(a.layer,[0,1,4,8,20])
print(a.groupby('range',observed=True)[m+['dev']].mean().round(4).to_string())
c=pd.read_csv('c2.csv')
print(c.groupby('mode')[['fix','net']].mean())
print(c[c['last']==0].groupby('mode')[['fix','net']].mean())
print(c.groupby(['d','mode']).fix.mean().unstack().round(4))
import numpy as np
idx=pd.MultiIndex.from_product([[1,4,8,12,20],range(4300,4380)])
ix=np.random.default_rng(555).integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
def ci(v):
 q=v.groupby(['d','seed']).agg(['sum','count']).reindex(idx,fill_value=0)
 print(len(v),v.mean(),np.quantile(q['sum'].values[ix].sum((1,2))/q['count'].values[ix].sum((1,2)),[.025,.975]))
p=c[c['last']==0].pivot(index=['d','seed','trial'],columns='mode',values='fix')
ci(p[3]-p[1])
z=a[a.layer>=9].set_index(['d','seed'])
ci(z.half-z.random)
