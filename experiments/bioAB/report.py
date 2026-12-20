import numpy as np,pandas as pd
for name in ('base','deep','wave'):
 t=pd.read_csv(name+'.csv')
 assert t.groupby(['depth','seed','budget']).size().eq(8).all()
 def summarize(a):
  return pd.Series(dict(n=len(a),repair=a.fix.sum()/a.needed.sum(),keep=1-a.damage.sum()/(128-a.needed).sum(),perfect=((a.fix==a.needed)&(a.damage==0)).mean(),exact=a.exact.mean(),avg_first=a.first_count.mean(),multi=(a.multi>0).mean(),harm=a.first_harm.mean(),best=a.first_best.sum()/sum(a.first_count>0),probes=a.probes.mean()))
 for keys,suffix in [(['budget','mode'],'summary'),(['budget','mode','depth'],'depth')]:
  tab=t.groupby(keys).apply(summarize,include_groups=False)
  tab.to_csv(name+'_'+suffix+'.csv')
  print((tab if suffix=='summary' else tab.loc[128,'delay01']).round(4).to_string())
 rng=np.random.default_rng(28900)
 out=[]
 for b,a in t.groupby('budget'):
  c=a[a['mode']=='central']
  idx=rng.integers(len(c),size=(2000,len(c)))
  for mode,r in a.groupby('mode'):
   assert np.array_equal(c[['depth','seed']].values,r[['depth','seed']].values)
   def boot(x):return x.to_numpy()[idx].sum(1)
   fix=boot(r.fix.reset_index(drop=True)-c.fix.reset_index(drop=True))/boot(c.needed)
   keep=boot(c.damage.reset_index(drop=True)-r.damage.reset_index(drop=True))/boot(128-c.needed)
   out.append([b,mode,*np.quantile(fix,[.025,.975]),*np.quantile(keep,[.025,.975])])
 pd.DataFrame(out,columns=['budget','mode','fix_lo','fix_hi','keep_lo','keep_hi']).to_csv(name+'_paired.csv',index=False)
