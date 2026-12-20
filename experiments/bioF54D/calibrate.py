import pandas as pd
x=pd.concat(pd.read_csv(f'dev{i}.csv') for i in range(8))
assert len(x)==768
t=x.groupby('mode')[['factor','edits']].mean()
print(t)
open('rates.txt','w').write(' '.join(str(t.factor[(t.edits[:9]-v).abs().idxmin()]) for v in t.edits[9:]))
