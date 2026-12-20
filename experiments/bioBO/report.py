import numpy as np,pandas as pd
names=['local','BL','BO','hard','BN','combo','stale','path']
def read(k,ds):
 a=pd.concat([pd.read_csv(k+str(d)+'.csv') for d in ds])
 a['mode']=a['mode'].apply(lambda i:names[i])
 return a
r=read('r',[1,4,8,12,20])
t=read('t',[8,12,20])
assert (r.groupby(['d','seed','t']).size()==8).all()
assert (t.groupby(['d','seed','t']).size()==24).all()
t['acc']=1-(t.need-t.fix+t.hurt)/128
t['base']=1-t.need/128
t['complete']=t.acc==1
def ci(a,y):
 p=a.pivot(index=['d','seed','t'],columns='mode',values=y)
 rng=np.random.default_rng(55)
 idx=pd.MultiIndex.from_product([sorted(a.d.unique()),range(4400 if a.seed.min()<4500 else 4500,4480 if a.seed.min()<4500 else 4580)])
 ix=rng.integers(0,80,(3000,len(idx)//80,80))+np.arange(len(idx)//80)[None,:,None]*80
 for m,n in [('BO','BL'),('BN','local'),('BN','stale'),('combo','BN'),('combo','local')]:
  q=(p[m]-p[n]).groupby(['d','seed']).agg(['sum','count']).reindex(idx,fill_value=0)
  print(m,n,round((p[m]-p[n]).mean(),5),np.quantile(q['sum'].values[ix].sum((1,2))/q['count'].values[ix].sum((1,2)),[.025,.975]))
for h in [0,1,4,8]:
 b=r[r.minhop>=h]
 g=b.groupby('mode')[['fix','net','damage','signal']].mean()
 g.to_csv('repair%d.csv'%h)
 print(h,len(b)//8,g.fix.round(4).to_dict())
 if h==4:print(g.round(5));ci(b,'fix')
for k in ['step','on','d']:
 x=t if k=='step' else t[t.step==32]
 g=x.groupby([k,'mode'])
 a=g[['base','acc','edits','complete','exact','trained']].mean()
 a['corrected']=g.fix.sum()/g.need.sum();a['kept']=1-g.hurt.sum()/(128*g.size()-g.need.sum())
 a['availability']=g.signal.sum()/g.edits.sum()
 a.to_csv(k+'.csv')
 if k=='step':print(len(t)//24,a.loc[32].round(5).to_string())
 else:print(a.acc.unstack().round(4).to_string())
ci(t[t.step==32],'acc')
