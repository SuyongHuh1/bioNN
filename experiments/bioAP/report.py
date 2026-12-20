import pandas as pd, numpy as np, glob
a=pd.concat([pd.read_csv(f) for f in sorted(glob.glob("t*_*.csv"))],ignore_index=True)
assert len(a)==1440
m=a[a['mode']=='memory']
ref=pd.read_csv('reference.csv')
c=m.merge(ref,on=['d','seed','f'],suffixes=('','_orig'),validate='one_to_one')
assert len(c)==288
for col in ['need','fix','damage','exact']:assert (c[col]==c[col+'_orig']).all()
def metrics(x):
 return pd.Series(dict(n=len(x),fix=x.fix.sum()/x.need.sum(),keep=1-x.damage.sum()/(128-x.need).sum(),perfect=((x.fix==x.need)&(x.damage==0)).mean(),train=x.train.mean(),edits=x.edits.mean(),checks=x.extra.mean(),exact=x.exact.mean()))
s=a.groupby(['f','mode']).apply(metrics,include_groups=False)
s.to_csv('results.csv'); print(s.round(4).to_string())
t=m.assign(end=np.select([m.train==0,m.best_end>0,m.pair==1,m.pair==2,m.pair==3],['solved','single','same','adjacent','other'],default='none'))
p=pd.crosstab(t.f,t.end);p.to_csv('diagnosis.csv');print(p)
print(m.groupby('f')[['positive_steps','good','bad','neutral','missed']].sum())
rng=np.random.default_rng(948)
out=[]
for (f,mode),x in a.groupby(['f','mode']):
 base=m[m.f==f]
 assert (x.seed.values==base.seed.values).all()
 ix=rng.integers(len(x),size=(5000,len(x)))
 def boot(z):return z[ix].sum(1)
 delta=boot(x.fix.values-base.fix.values)/boot(x.need.values)
 keep=boot(base.damage.values-x.damage.values)/boot(128-x.need.values)
 out.append([f,mode,*np.quantile(delta,[.025,.975]),*np.quantile(keep,[.025,.975])])
pd.DataFrame(out,columns=['f','mode','fix_lo','fix_hi','keep_lo','keep_hi']).to_csv('ci.csv',index=False)
