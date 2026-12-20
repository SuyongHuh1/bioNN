import pandas as pd,numpy as np
a=pd.concat([pd.read_csv(f'r{d}.csv') for d in (1,4,8,12,20)])
assert len(a)==43200
a['acc']=1-(a.need-a.fix+a.damage)/128
a['base']=1-a.need/128
a['clean']=a.lesion==2
ids=['depth','seed','lesion','condition','step']
b=a.pivot(index=ids,columns='mode',values='edits')
assert (b.AZ==b.matched).all()
assert not a[(a.clean)&(a.condition!='vary32')].edits.any()
for k in ('all','depth','lesion'):
 g=a.groupby(['clean','condition','step','mode']+([] if k=='all' else [k]))
 t=g[['base','acc','edits','bystanders','offEdits','restored','fill']].mean()
 t['fix']=g.fix.sum()/g.need.sum()
 t['keep']=1-g.damage.sum()/(128*g.size()-g.need.sum())
 for x in ['firstCell','firstContact']:t[x]=g[x].sum()/g.mass.sum()
 t.to_csv(k+'.csv')
 if k=='all':
  for c,z in [(False,'fixed64'),(True,'vary32')]:print(t.loc[c,z,64].round(5).to_string())
  print(t.loc[False,'fixed64'].unstack().acc)
 elif k=='depth':print(t.loc[False,'fixed64',64].unstack().acc)
 else:print(t.loc[False,'fixed64',64].unstack().acc)
rng=np.random.default_rng(452)
idx=rng.integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
d=a[(a.step==64)&(~a.clean)&(a.condition=='fixed64')]
print('matched fill',d.fill.sum(),(d.fill>0).sum(),d[d['mode']=='matched'].edits.sum())
for metric in ['acc','offEdits']:
 x=d.groupby(['depth','seed','mode'])[metric].mean().unstack()
 if metric=='acc':x['base']=d.groupby(['depth','seed']).base.mean()
 for m in x:
  if m=='AZ':continue
  v=(x.AZ-x[m]).to_numpy()
  print(metric,'AZ -',m,v.mean(),np.quantile(v[idx].mean((1,2)),[.025,.975]))
