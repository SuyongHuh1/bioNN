import pandas as pd,numpy as np
a=pd.concat([pd.read_csv(f'e{d}.csv') for d in (1,4,8,12,20)])
assert len(a)==14400
a['acc']=1-(a.need-a.fix+a.damage)/128
a['base']=1-a.need/128
a['clean']=a.lesion==2
ids=['depth','seed','lesion','condition','step']
b=a.pivot(index=ids,columns='mode',values='edits')
assert (b.combo==b.mCombo).all()
for k in ('all','depth','lesion'):
 g=a.groupby(['clean','condition','step','mode']+([] if k=='all' else [k]))
 t=g[['base','acc','edits','bystanders','restored','fill','touched','hits','marked','trueMarks']].mean()
 t['fix']=g.fix.sum()/g.need.sum()
 t['keep']=1-g.damage.sum()/(128*g.size()-g.need.sum())
 t['direct']=1-g.offEdits.sum()/g.edits.sum()
 t.to_csv('extra'+k+'.csv')
 if k=='all':
  print(t.loc[False,'fixed64',64].round(5).to_string())
  print(t.loc[True].xs(64,level='step').acc.unstack().round(5).to_string())
 elif k=='lesion':print(t.loc[False,'fixed64',64].unstack()[['acc','touched','trueMarks']].round(4).to_string())
rng=np.random.default_rng(454)
idx=rng.integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
d=a[(a.step==64)&(~a.clean)&(a.condition=='fixed64')]
for metric in ['acc','touched']:
 x=d.groupby(['depth','seed','mode'])[metric].mean().unstack()
 x['base']=d.groupby(['depth','seed']).base.mean()
 for m,n in [('combo','BBsum'),('combo','mCombo'),('BC','BBsum')]:
  v=(x[m]-x[n]).to_numpy()
  print(metric,m,n,v.mean(),np.quantile(v[idx].mean((1,2)),[.025,.975]))
print(d.groupby('mode').agg(noMarks=('trueMarks',lambda x:(x==0).sum()),noEdits=('edits',lambda x:(x==0).sum())))
v=d.pivot(index=['depth','seed','lesion'],columns='mode',values='cellmask')
for a,b in [('BBsum','BC'),('BC','BBsum'),('combo','BBsum')]:
 print(a,'only vs',b,sum(int(x&~y).bit_count() for x,y in zip(v[a],v[b])))
