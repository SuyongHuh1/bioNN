"""Check the previous runner and summarize the observer-only diagnostics."""
from pathlib import Path
import sys
from hashlib import sha256
import pandas as pd
import numpy as np
out=Path(sys.argv[1])
key=['seed','d','mix','arm']
cols=['pre','sep0','graph']
old=pd.read_csv(out/'ref.csv')
old=old.query("layer=='both' and point=='h12' and arm in ['native','self']").set_index(key).sort_index()[cols]
dev=pd.read_csv(out/'dev-audit.csv').set_index(key).sort_index()[cols]
assert len(dev)==64 and old.equals(dev)
print('reference pre,sep0,graph: 64 paired development rows, no differences')
z=pd.read_csv(out/'test-audit.csv')
assert len(z)==256*16 and not z.duplicated(key).any()
assert z.n.eq(24).all() and z.nCtrl.eq(288).all()
assert set(z.seed)==set(range(96101,96357))
assert z.immediate.le(z.n-z.separate).all()
assert z.separateDelayed.le(z[['separate','delayed']].min(axis=1)).all()
assert z.delayed.sub(z.separateDelayed).le(z.n-z.separate).all()
assert z.maxJ64.lt(1.e-9).all()
g=z.groupby(key[1:])
s=g[['n','separate','immediate','delayed','separateDelayed','nCtrl','high32']].sum()
s=s.join(g[['mag','maxJ32','maxJ64','drift']].max()).join(g[cols].mean()/12)
s['nSeedsWithHigh32']=g.high32.apply(lambda x:int(sum(x>0)))
s.to_csv(out/'audit.csv',float_format='%.12g')
print('control series, high32, maxJ32, maxJ64, drift',z.nCtrl.sum(),z.high32.sum(),z.maxJ32.max(),z.maxJ64.max(),z.drift.max())
a=pd.read_csv(out/'test.csv')
assert np.isfinite(a.select_dtypes('number')).all().all()
x=a.query("order=='SE' and cut=='live'").set_index(key).sort_index()
np.testing.assert_allclose(x.pre,z.set_index(key).sort_index().pre/12,atol=1e-11)
b=a.query("order=='SE' and cut=='bit'").set_index(key).sort_index()
assert (x[['write','shift','pulse','flip','opp','mask','eligible']]==b[['write','shift','pulse','flip','opp','mask','eligible']]).all().all()
assert a.query("order=='SE' and cut=='all'")[['absj','pulse','flip','absnext']].eq(0).all().all()
assert a.query("order=='SE' and arm=='self'")['mask'].eq(0).all()
print('seed-paired bit control, identical immediate write/shift and terminal pulse diagnostics')
for k in ['dev-audit.csv','test-audit.csv','ref.csv','audit.csv']:
    print(sha256((out/k).read_bytes()).hexdigest(),k)
