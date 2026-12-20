import numpy as np,pandas as pd,sys
n=sys.argv[1]
a=pd.concat([pd.read_csv(f'r{n}_{d}.csv') for d in [4,8,12,20]],ignore_index=True)
assert a.groupby(['depth','seed']).size().nunique()==1
def calc(x):
 observed=x.name if isinstance(x.name,str) else x.name[-1]
 offline=observed in ['positive','avoid']
 return pd.Series(dict(n=len(x),fix=x.fix.sum()/x.need.sum(),keep=1-x.damage.sum()/(128-x.need).sum(),perfect=((x.need==x.fix)&(x.damage==0)).mean(),exact=x.exact.mean(),coverage=np.nan if offline else x.covered.mean()/(128*int(a.queries.iloc[0]/(128+8*18*a.depth.iloc[0]*16))),misrecall=np.nan if offline else x.wrong_labels.sum()/x.covered.sum(),queries=x.queries.mean(),nonempty=x.nonempty.mean()))
for level in [[],['depth']]:
 t=a.groupby(level+['mode']).apply(calc,include_groups=False)
 t.to_csv('r'+n+('depth' if level else 'summary')+'.csv')
 if not level:print(t.round(5).to_string())
c=a[a['mode']=='direct']
rng=np.random.default_rng(91)
out=[]
for mode,x in a.groupby('mode'):
 assert np.array_equal(c[['depth','seed']].values,x[['depth','seed']].values)
 idx=rng.integers(len(c),size=(5000,len(c)))
 def bs(z):return z[idx].sum(1)
 f=bs(x.fix.values-c.fix.values)/bs(x.need.values)
 h=bs(c.damage.values-x.damage.values)/bs(128-x.need.values)
 out.append([mode,*np.quantile(f,[.025,.975]),*np.quantile(h,[.025,.975])])
pd.DataFrame(out,columns=['mode','fix_lo','fix_hi','keep_lo','keep_hi']).to_csv('r'+n+'ci.csv',index=False)
