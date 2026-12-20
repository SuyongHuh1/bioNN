import numpy as np,pandas as pd,sys
prefix=sys.argv[1]
a=pd.concat([pd.read_csv(f'{prefix}{d}.csv') for d in (4,8,12,20)],ignore_index=True)
assert a.groupby(['depth','seed']).size().nunique()==1
def calc(x):
 return pd.Series(dict(n=len(x),fix=x.fix.sum()/x.need.sum(),keep=1-x.damage.sum()/(128-x.need).sum(),perfect=((x.need==x.fix)&(x.damage==0)).mean(),exact=x.exact.mean(),useful=x.positive.sum()/x.possible.sum(),top=x.top.sum()/x.possible.sum(),harm=(x.chosen_gain<0).mean(),probes=x.probes.mean()))
for level in [[],['depth']]:
 t=a.groupby(level+['b','k','ag']).apply(calc,include_groups=False)
 t.to_csv(prefix+('depth' if level else 'summary')+'.csv')
 print((t.loc[20] if level else t).round(4).to_string())
rng=np.random.default_rng(5190)
rows=[]
for (b,k,ag),x in a.groupby(['b','k','ag']):
 c=a[(a.b==b)&(a.k==2)&(a.ag==1)]
 assert np.array_equal(c[['depth','seed']].values,x[['depth','seed']].values)
 idx=rng.integers(len(x),size=(5000,len(x)))
 def bs(z):return z[idx].sum(1)
 f=bs(x.fix.values-c.fix.values)/bs(x.need.values)
 h=bs(c.damage.values-x.damage.values)/bs(128-x.need.values)
 rows.append([b,k,ag,*np.quantile(f,[.025,.975]),*np.quantile(h,[.025,.975])])
pd.DataFrame(rows,columns=['b','k','ag','fix_lo','fix_hi','keep_lo','keep_hi']).to_csv(prefix+'ci.csv',index=False)
