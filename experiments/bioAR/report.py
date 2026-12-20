import glob,numpy as np,pandas as pd
def load(p):return pd.concat([pd.read_csv(f) for f in sorted(glob.glob(p))],ignore_index=True)
a=load('a[0-9]*.csv');a=a[a.stall==1]
print(a.groupby('kind')[['pool','hit','strict','off2','on2','matched','within','within_hit']].sum().to_string())
print(a.groupby('kind')[['gain','testgain','within_fit','within_eval']].agg(['mean',lambda v:(v>0).sum()]).to_string())
print(a.groupby(['f','kind']).gain.agg(['mean',lambda v:(v>0).sum()]))
a.groupby(['f','kind']).sum().to_csv('a_totals.csv')
rng=np.random.default_rng(7126)
def stats(z):
 x=z.groupby(['d','seed']).sum()
 n=x.pop('ct').values
 ix=rng.integers(len(n),size=(5000,len(n)))
 for k in x:
  v=x[k].values
  print(k,np.round([v.sum()/n.sum(),*np.quantile(v[ix].sum(1)/n[ix].sum(1),[.025,.975])],5))
p=a[a.kind=='swap'].reset_index(drop=True)
q=a[a.kind=='parallel'].reset_index(drop=True)
assert (p[['d','seed','f']]==q[['d','seed','f']]).all().all()
z=p[['d','seed']].copy();z['ct']=1
for k in ['gain','testgain','within_fit','within_eval']:
 z[k]=p[k]-q[k];z[k+'_positive']=(p[k]>0).astype(int)-(q[k]>0).astype(int)
stats(z)
b=load('b[0-9]*.csv')
assert b.groupby(['d','seed','task']).size().eq(5).all()
def agg(x):return pd.Series(dict(n=len(x),fix=x.fix.sum()/x.need.sum(),keep=1-x.damage.sum()/(128-x.need).sum(),test=1-(x.need-x.fix+x.damage).mean()/128,perfect=x.perfect.mean(),exact=x.exact.mean(),accepted=x.accepted.mean(),drift=x.drift.mean(),patterns=x.pattern_count.mean()))
for k in [[],['d']]:
 t=b.groupby(k+['task','mode']).apply(agg,include_groups=False)
 t.to_csv('b_depth.csv' if k else 'b_summary.csv')
 if not k: print(t.round(4).to_string())
for task,g in b.groupby('task'):
 print('task',task)
 x=g[g['mode']=='swap'].reset_index(drop=True)
 z=x[['d','seed']].copy();z['ct']=1
 for m in ['free','parallel','crossSwap','crossFree']:
  y=g[g['mode']==m].reset_index(drop=True)
  z[m]=(x.fix-x.damage-y.fix+y.damage)/128
 stats(z)
