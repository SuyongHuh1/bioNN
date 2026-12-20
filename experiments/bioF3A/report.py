import pandas as pd,numpy as np
def data(prefix='r',lo=7000):
 return pd.concat([pd.read_csv(f'{prefix}{lo}_{i}.csv') for i in range(8)],ignore_index=True)
def ci(x):
 x=np.array(x); return np.round([x.mean(),*np.quantile(np.random.default_rng(877).choice(x,(5000,len(x))).mean(1),[.025,.975])],5)
if __name__=='__main__':
 for lo,n in [(6000,64),(7000,256)]:
  x=data(lo=lo)
  assert len(x)==n*220
  m=x.groupby(['sc','mode','rep','condition']).mean()
  m.to_csv(f'means{lo}.csv')
  print(m['align'].unstack().round(4).to_string() if lo==7000 else m.query('rep==16')['align'].unstack().round(3).to_string())
  if lo==7000:
   for sc in [0,1]:
    for j in range(2,5):
     a=x.query('rep==16 and sc==@sc and mode==@j').pivot(index='seed',columns='condition',values='align')
     print(sc,j,'rest64',ci(a.rest64),'vs shuffle',ci(a.rest64-a.shuffle),'vs alt',ci(a.rest64-a.alternating),'partial',ci(a.partial))
   print(m.query("rep==16 and condition=='rest64'").round(4))
