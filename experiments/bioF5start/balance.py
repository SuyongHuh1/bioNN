import pandas as pd
x=pd.concat(pd.read_csv(f'deep_{i}.csv') for i in range(8))
for k,a in x[x['mode']==2].groupby('cutoff'):
 f=a['fix'].sum();net=((a.acc-a.initial)*4).sum();g=(a.edits-a.fallback).sum()
 print(k,len(a),g,f,net,net-f)
