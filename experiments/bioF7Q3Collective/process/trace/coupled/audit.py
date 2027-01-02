"""Compare with the exact prior development artifact (never tune on it)."""
from pathlib import Path
from hashlib import sha256
import pandas as pd
import sys
b=Path(sys.argv[1])
ref=Path(__file__).resolve().parent.parent/'irregular/out/time-checks.txt'
digest=ref.read_text().splitlines()[0].split()[1]
prior=b/'irr/time-dev.csv'
assert sha256(prior.read_bytes()).hexdigest()==digest
cols='ctrl pre sep graph switch ok after final own peer spill keep'.split()
old=pd.read_csv(prior)
cur=pd.read_csv(b/'coupled/old.csv').query('given==0 and noise==0 and kind=="adapt"')
m=cur.rename(columns={'env':'arm'}).merge(old,on=['seed','d','mix','arm'],validate='one_to_one')
assert len(m)==192
for c in cols:
    assert m[c+'_x'].equals(m[c+'_y'])
print('original',digest,'rows',len(m),'metrics',len(cols),'mismatches',0)
