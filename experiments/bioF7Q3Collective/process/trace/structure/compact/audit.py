from pathlib import Path
from hashlib import sha256
import pandas as pd
import numpy as np
import sys
d=Path(sys.argv[1])
key=['seed','d','mix','env','point']
x=pd.read_csv(d/'dev.csv')
z=pd.read_csv(d/'compactref.csv').query("arm=='native'").copy()
z['point']='e'+z.k.astype(str)
z['s']=z[['sa','sb','sc','sd']].mean(axis=1)
z['e']=z[['ea','eb','ec','ed']].mean(axis=1)
z['p']=z.acc
cols="pre graph sep ok pair seen s e p a b c d0 sb sd".split()
q=x.loc[x.arm.eq("native") & x.point.isin(z.point)].set_index(key).sort_index()
v=z.set_index(key).sort_index()
assert v.index.equals(q.index) and len(v)==288
err=abs(q[cols]-v[cols])
print('redirect vs native,',len(v),'rows by',len(cols),'fields, max error',err.max().max())
assert err.max().max()<1.e-10
for f in ['dev.csv','compactref.csv']:
    print(f,sha256((d/f).read_bytes()).hexdigest())
if len(sys.argv)>2:
    x=pd.read_csv(d/'test.csv')
    assert (x.writes>=x.changes-1e-8).all()
    assert x.tie.between(0,1).all()
    assert (x.ok<=x[['s','e','p','sb','sd','a']].min(axis=1)+1e-9).all()
    assert x.loc[x.point=='first','pair'].eq(0).all()
    ix=x.set_index(key+['arm']).sort_index()
    def get(arm):
        return ix.xs(arm,level='arm')
    t=get('thin')
    for name in x.arm.unique():
        v=get(name)
        same=['graph','sep','flips']
        if name not in ['native','free']:
            same+=['move']
        if name in ['q6','q8','q10','q12','early']:
            same+=['reads','writes']
        np.testing.assert_array_equal(v[same],t[same])
        if name.startswith('q'):
            assert v.peak.max()<=4
        else:
            assert v.clip.max()==0
    print('matched routing and update counts OK')
