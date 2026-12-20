import pandas as pd,numpy as np
x=pd.concat(pd.read_csv(f'dev{i}.csv') for i in range(8))
r=x.groupby(['mode','lambda'])[['edits','errors']].sum()
r['ratio']=r.edits/r.errors
print(r)
open('rates.txt','w').write(','.join(str(np.log(r.loc[m].ratio).abs().idxmin()) for m in (2,3,4)))
