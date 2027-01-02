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
            assert v['clip'].max()==0
    print('matched routing and update counts OK')
    for name in ('q6','q8','q10','q12'):
        v=get(name)
        fields='ok pair s e p'.split()
        delta=(v[fields]-t[fields])
        use=delta.reset_index().query("mix=='noBB' and d==0 and env=='both' and point=='e6'")
        assert len(use)==256
        print(name,'main e6 max absolute per-seed delta vs thin',use[fields].abs().max().to_dict())
        groups=delta.groupby(level=key[1:]).mean()
        print(name,'168 conditions, ok delta min, max, same',groups.ok.min(),groups.ok.max(),int((groups.ok.abs()<1e-10).sum()))
        print(name,'max mean clip & tie',v.groupby(level=key[1:])[['clip','tie']].mean().max().to_dict())
    for p in ['e6','mix12','e24','mix24']:
        z=x.query("arm=='q8' and d==0 and mix=='noBB' and env=='gridR' and point==@p")
        from math import sqrt
        n=len(z);k=int((z.ok==1).sum());p0=k/n;u=1.959963984540054
        lo=(p0+u*u/(2*n)-u*sqrt(p0*(1-p0)/n+u*u/(4*n*n)))/(1+u*u/n)
        print('gridR noBB d0 q8',p,'N',k,'Wilson lower',max(0,lo))
