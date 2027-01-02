from pathlib import Path
import pandas as pd
import numpy as np
import sys
from analyze import load
d=Path(sys.argv[1])
key=['seed','d','mix']
z=load(d/'dev.csv',97001,4)
prev=pd.read_csv(d/'ref.csv')
a=prev.query("arm=='native' and order=='SE' and cut=='live'").set_index(key).sort_index()
b=z.query("env=='both' and arm=='native' and k==1").set_index(key).sort_index()
cols='pre sep ok pair seen a b c d0 acc ms me margin j'.split()
assert len(a)==32 and a.index.equals(b.index)
err=np.abs((a[cols]-b[cols]).to_numpy())
print('native first S and E vs order_effect',len(a),'rows by',len(cols),'fields, max error',err.max())
np.testing.assert_allclose(err,0,atol=1e-10)
