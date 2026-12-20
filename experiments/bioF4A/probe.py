import pandas as pd,numpy as np
def read(k):return pd.concat([pd.read_csv(k+str(i)+'.csv') for i in range(8)],ignore_index=True)
a=read('probe');b=read('context')
key=['seed','gap','mode','rev']
z=a.merge(b.groupby(key).sim.mean(),on=key,validate='1:1')
assert len(z)==8192 and abs(z.sim-z['align']).max()<2e-6
for k in ['before','during','late','partner']:a[k+'Any']=a[k]>0
print(a.groupby(['gap','mode']).mean().round(5).to_string())
print(a.query('late>0').groupby(['gap','mode'])[['win','both']].mean())
