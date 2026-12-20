import pandas as pd,numpy as np
x=pd.concat(pd.read_csv(f'dev{i}.csv') for i in range(8))
r=x.groupby('lambda')[['edits','errors']].sum()
r['ratio']=r.edits/r.errors
assert len(r)==7
print(r)
open('rate.txt','w').write(str(np.log(r.ratio).abs().idxmin()))
