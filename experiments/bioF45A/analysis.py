import pandas as pd
def load(prefix):return pd.concat(pd.read_csv(prefix+str(i)+'.csv') for i in range(8))
df=load('runs')
keys=list(df.columns[:6]);metrics=list(df.columns[6:])
assert len(df)==1024*96 and not df.duplicated(keys).any() and not df.isna().any().any()
assert df.query('d==16').groupby([k for k in keys if k!='fixed'])[metrics].nunique().max().max()==1
print('d=16 schedules identical')
df[metrics]*=100
dev=df.query('seed<15000 and xor_task==1 and fixed==1 and 0<d<16')
pick=dev.groupby('d').acc.mean().idxmax()
print('dev',dev.groupby('d').acc.mean(),'selected',pick)
def ci(x):
 m=x.mean();w=1.96*x.sem()
 return m,m-w,m+w
a=df.query('seed>=15000')
print(a.groupby(['xor_task','fixed','gap','d'])[metrics].mean().round(4).to_string())
print(a.groupby(['xor_task','fixed','d'])[metrics].mean().round(4).to_string())
ok=True
for fixed in [1,0]:
 b=a[(a.xor_task==1)&(a.fixed==fixed)].groupby(['seed','d']).acc.mean().unstack()
 for ref in [0,16,50]:
  delta=b[pick]-(b[ref] if ref!=50 else 50)
  print('fixed',fixed,'ref',ref,ci(delta))
  ok=ok and ci(delta)[1]>0
print('pass',ok)
df.assign(new=df.seed>=15000).groupby(['new','xor_task','fixed','gap','d'])[metrics].mean().to_csv('summary.csv')
