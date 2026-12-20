import pandas as pd,numpy as np
a=pd.read_csv('replay.csv')
assert len(a)==86400
a=a[a.harm>0].copy()
m=['random','single','joint','shift','global']
for col in m:a[col]=1-(1-a[col])**8
a['trigger']=a.local/256
a['conditional']=a.trigger*a.joint+(1-a.trigger)*a.random
a['hops']=a.layer-1
print(len(a));print(a[m+['trigger','conditional']].mean())
for by in ['hops','k','d']:
 g=a.groupby(by)[m+['trigger','conditional']].mean()
 g.to_csv(by+'.csv')
 if by!='d':print(g.round(4).to_string())
c=pd.read_csv('credit.csv')
print(len(c)/5);print(c.groupby('mode')[['fix','net','newerr']].mean());print(c.groupby(['d','mode']).fix.mean().unstack())
rng=np.random.default_rng(554);ix=rng.integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
idx=pd.MultiIndex.from_product([[1,4,8,12,20],range(4200,4280)])
def ci(t,u,v):
 x=(t[u]-t[v]).groupby(['d','seed']).agg(['sum','count']).reindex(idx,fill_value=0)
 print(u,v,x['sum'].sum()/x['count'].sum(), np.quantile(x['sum'].values[ix].sum((1,2))/x['count'].values[ix].sum((1,2)),[.025,.975]))
for b in [a,a[a.hops>=1],a[a.hops>=8]]:
 print('N',len(b));ci(b.set_index(['d','seed']),'joint','random');ci(b.set_index(['d','seed']),'joint','single')
for col in ['fix','net','newerr']:
 print(col)
 p=c.pivot(index=['d','seed','trial'],columns='mode',values=col)
 for j in [3,4]:
  ci(p,j,1)
