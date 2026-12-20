import pandas as pd, numpy as np
a=pd.concat([pd.read_csv(f'r{d}.csv') for d in [1,4,8,12,20]])
assert len(a)==9600
a['acc']=1-(a.need-a.fix+a.damage)/128
assert np.allclose(a.acc,a.accuracy,atol=1e-6)
assert a.groupby(['seed','depth','lesion']).need.nunique().max()==1
id=['seed','depth','lesion']
def data(m):return a[a['mode']==m].set_index(id).sort_index()
assert data('AWStrict').drop(columns='mode').equals(data('synMean').drop(columns='mode'))
for name,b,keys in [('all',a[a.lesion<2],['mode']),('depth',a[a.lesion<2],['depth','mode']),('type',a,['lesion','mode'])]:
 g=b.groupby(keys)
 t=g[['acc','edits','bystanders','restored']].mean()
 t['fix']=g.fix.sum()/g.need.sum()
 t['keep']=1-g.damage.sum()/(128*g.size()-g.need.sum())
 t.to_csv(name+'.csv')
 if name=='all':print(t.round(5).to_string(),1-b.need.mean()/128)
 if name=='type':print(t.loc[2].round(5).to_string())
rng=np.random.default_rng(450)
idx=rng.integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
for m in ['cell','syn64','AWStrict','syn8']:
 def score(mode):
  x=data(mode).reset_index()
  return x[x.lesion<2].groupby(['depth','seed']).acc.mean().to_numpy()
 v=score(m)-score('AW')
 print(m,v.mean(),np.quantile(v[idx].mean((1,2)),[.025,.975]))
