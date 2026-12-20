import numpy as np,pandas as pd
a=pd.concat([pd.read_csv(f'eq{i}.csv') for i in range(8)])
for x in [a,a.query('eligible==1')]:
 print(len(x),x.seed.nunique(),x.strict.sum(),x.query('strict==1').seed.nunique())
 print(x.groupby('overlap').agg(n=('a','size'),strict=('strict','sum'),effect=('split','mean')))
 y=x.groupby('seed').split.mean()
 print('effect',y.mean(),np.quantile(np.random.default_rng(88).choice(y,(5000,len(y))).mean(1),[.025,.975]))
