"""Descriptive checks registered after the primary results. Never replace those results."""
import sys
from pathlib import Path
from fractions import Fraction as Q
from hashlib import sha256
import pandas as pd
import numpy as np
out=Path(sys.argv[1])
a=pd.read_csv(out/'test-audit.csv')
t=pd.read_csv(out/'test.csv')
d=pd.read_csv(out/'detail.csv')
def save(frame,name):
    frame.to_csv(out/name,index=False,float_format='%.12g')
    print(sha256((out/name).read_bytes()).hexdigest(),name)
assert len(d)==512 and not d.duplicated(['seed','arm']).any()
assert (d.over<=d.different).all() and (d.different<=d.stable).all() and (d.stable<=d.separate).all()
assert (d.n==24).all()
rows=[]
for (dist,mix,arm),g in a.groupby(['d','mix','arm']):
    assert len(g)==256
    rows.append([dist,mix,arm,g.mag.median(),g.mag.max(),int((g.mag>10).sum()),int((g.mag>100).sum())])
save(pd.DataFrame(rows,columns=['d','mix','arm','medianPeak','maxPeak','over10','over100']),'peaks.csv')
print('seeds with any peak above 10',a[a.mag>10].groupby('arm').seed.nunique().to_dict())
a=a.query("d==0 and mix=='noBB'")
t=t.query("d==0 and mix=='noBB'")
skip=set(a.loc[a.mag>10,'seed'])
ix=['arm','seed']
flip=t.query("order=='SE' and cut=='live'").set_index(ix).sort_index().flip
np.testing.assert_allclose(flip, d.set_index(ix).sort_index()[['old','new']].sum(axis=1)/48,atol=1e-12)
assert d.set_index(ix).sort_index().separate.equals(a.set_index(ix).sort_index().separate)
save(d.drop(columns=['seed']).groupby('arm',as_index=False).sum(),'signs.csv')
print(sha256((out/'detail.csv').read_bytes()).hexdigest(),'detail.csv')
rows=[]
for arm in ['native','self']:
    for subset in ['all','boundedPair']:
        keep=t[t.arm==arm]
        if subset!='all':keep=keep[~keep.seed.isin(skip)]
        v,bit,seq=(keep[(keep.order==o)&(keep.cut==k)].set_index('seed').sort_index()
                   for o,k in [('SE','live'),('SE','bit'),('shuffle','live')])
        assert v.index.equals(bit.index) and v.index.equals(seq.index)
        rows.append([arm,subset,len(v),(v.j-bit.j).mean(),(v.next-bit.next).mean(),seq.ok.mean(),
                     seq.pair.mean(),(seq.a-seq.b-seq.c+seq.d0).mean(),seq.margin.mean()])
save(pd.DataFrame(rows,columns='arm subset count immediateJ delayedJ ok pair interaction margin'.split()),
     'sensitivity.csv')
# Alternating sign mode of the four-cycle. Read bias included, uniform iid visits.
f=Q(49,64)
K=[[1+f*(12 if i==j else 8 if (i-j)%2 else 0) for i in range(4)] for j in range(4)]
v=[1,-1,1,-1]
val=-4*f
assert all(sum(x*y for x,y in zip(row,v))==val*v[i] for i,row in enumerate(K))
factor=1-val/128
assert factor>1
print('four-cycle self eigenvalue, mean error factor',val,factor)
