"""Check raw records, including a separate run of the previous evaluator."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import analyze as a

d = Path(sys.argv[1])
x = pd.read_csv(d/'dev.csv')
y = pd.read_csv(d/'reference.csv')
k = 'seed d mix env point'.split()
cols = a.RAW[:a.RAW.index('sep0')]
q = x.query("route=='mean' and rule=='tag' and arm=='q8'").set_index(k).sort_index()
r = y.query("arm=='q8'").set_index(k).sort_index()
assert q.index.equals(r.index) and len(q)==672
np.testing.assert_array_equal(q[cols],r[cols])
print('compact q8 and mean/tag/q8 identical',len(q),'rows x',len(cols),'metrics')
a.digest(d/'dev.csv')
a.digest(d/'reference.csv')

def audit(b):
    assert len(b)==4*len(a.GRID)
    assert b.reads.eq(4).all() and b.peak.le(4).all()
    assert (b.absent <= b.sep0).all()
    assert (b.kept <= b.eligible).all() and (b.adds <= b.kept).all()
    assert (b.longer <= b.kept).all()
    assert (b.loc[b.rule.isin(['nest','raw']),'adds']==b.loc[b.rule.isin(['nest','raw']),'inner']).all()
    assert (b.loc[b.rule=='tag','eligible']==b.loc[b.rule=='tag','kept']).all()
    assert b.loc[b.arm=='one','two'].eq(0).all() and b.loc[b.arm!='d8','far'].eq(0).all()
    assert b.loc[b.arm=='d8','writes'].eq(16).all()
    group = b.set_index(k+['route','rule','arm']).sort_index()
    q=group.xs('q8',level='arm')
    for arm in ('d8','one','soft'):
        z=group.xs(arm,level='arm')
        assert q.index.equals(z.index)
        fields='graph sep sep0 sepF emptyF drift flips eligible kept inner longer adds absent move'.split()
        np.testing.assert_array_equal(q[fields],z[fields])
        expect={'d8':z.writes-z.far,'one':z.writes+q.two,'soft':z.writes}[arm]
        np.testing.assert_allclose(q.writes,expect,atol=1e-9,rtol=0)
    tag=q.xs('tag',level='rule')
    for rule in ('gate','nest','raw'):
        z=q.xs(rule,level='rule')
        assert tag.index.equals(z.index)
        fields='sep sep0 sepF emptyF drift eligible'.split()
        np.testing.assert_array_equal(tag[fields],z[fields])
        fields='inner longer kept'.split()
        np.testing.assert_array_equal(q.xs('gate',level='rule')[fields],z[fields])

audit(x)
print('matched design and counters checked in development')
if len(sys.argv)>2:
    blocks=0
    for b in pd.read_csv(d/'test.csv',chunksize=4*len(a.GRID)):
        audit(b)
        blocks+=1
    assert blocks==64
    print('matched design and counters checked in',blocks,'test blocks')
