import pandas as pd,numpy as np
a=pd.concat([pd.read_csv(f'f{d}.csv') for d in (1,4,8,12,20)])
assert len(a)==58800
a['acc']=1-(a.need-a.fix+a.damage)/128
a['base']=1-a.need/128
a['clean']=a.lesion==2
ids=['depth','seed','lesion','condition','step']
b=a.pivot(index=ids,columns='mode',values='edits')
for m in ['BA','BB','BBsum']:assert (b[m]==b['m'+m]).all()
assert not a[(a.clean)&(a.condition=='fixed64')].edits.any()
for k in ('all','depth','lesion'):
 g=a.groupby(['clean','condition','step','mode']+([] if k=='all' else [k]))
 t=g[['base','acc','edits','bystanders','offEdits','restored','fill','touched','hits']].mean()
 t['fix']=g.fix.sum()/g.need.sum()
 t['keep']=1-g.damage.sum()/(128*g.size()-g.need.sum())
 for x in ['firstCell','firstContact']:t[x]=g[x].sum()/g.mass.sum()
 t['direct']=1-g.offEdits.sum()/g.edits.sum()
 t.to_csv('follow'+k+'.csv')
 if k=='all':
  for c,z in [(False,'fixed64'),(True,'vary32'),(True,'pairs')]:print(t.loc[c,z,64].round(5).to_string())
  print(t.loc[False,'fixed64'].unstack().acc)
 else:print(t.loc[False,'fixed64',64].unstack()[['acc','base']].round(4).to_string())
rng=np.random.default_rng(453)
idx=rng.integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
d=a[(a.step==64)&(~a.clean)&(a.condition=='fixed64')]
print('fallback',d.fill.sum(),a[a.step==64].fill.sum())
for metric in ['acc','offEdits']:
 x=d.groupby(['depth','seed','mode'])[metric].mean().unstack()
 x['base']=d.groupby(['depth','seed']).base.mean()
 for m in ['BA','BB','BBsum']:
  for n in ['m'+m]+(['base'] if metric=='acc' else []):
   v=(x[m]-x[n]).to_numpy()
   print(metric,m,n,v.mean(),np.quantile(v[idx].mean((1,2)),[.025,.975]))
