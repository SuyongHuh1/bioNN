import pandas as pd, numpy as np
a=pd.concat([pd.read_csv(f'r{d}.csv') for d in [1,4,8,12,20]])
assert len(a)==32400
a['acc']=1-(a.need-a.fix+a.damage)/128
assert np.allclose(a.acc,a.accuracy,atol=1e-6)
assert a.groupby(['seed','depth','lesion']).need.nunique().max()==1
assert not a[a['mode']=='equal'].edits.any()
a['clean']=a.lesion==2
for k in [[],['depth'],['lesion']]:
 g=a.groupby(['clean','step','mode']+k)
 t=g[['acc','edits','bystanders','restored','gap']].mean()
 t['fix']=g.fix.sum()/g.need.sum()
 t['keep']=1-g.damage.sum()/(128*g.size()-g.need.sum())
 t.to_csv((k or ['all'])[0]+'.csv')
 if not k:
  print(t.loc[False,64].round(5).to_string(),t.loc[True,64].round(5).to_string(),sep='\n')
  print(t.loc[False].unstack().acc.round(4).to_string())
 elif k==['depth']:print(t.loc[False,64].unstack().acc.round(4).to_string())
b=a[(~a.clean)&(a.step==64)].groupby(['depth','seed','mode']).acc.mean().unstack()
rng=np.random.default_rng(451)
idx=rng.integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
for m,n in [('AY1','equal'),('AY2','equal'),('AY1','AX'),('AY1','frozen'),('AY1','AY2')]:
 v=(b[m]-b[n]).to_numpy()
 print(m,n,v.mean(),np.quantile(v[idx].mean((1,2)),[.025,.975]))
