"""Validate unchanged tag learner on previous development seeds."""
import csv,sys
from pathlib import Path
from hashlib import sha256
b=Path(sys.argv[1]);prior=b/'coupled/dev.csv'
expected=(Path(__file__).resolve().parent.parent/'coupled/out/checks.txt').read_text().splitlines()
assert sha256(prior.read_bytes()).hexdigest() in next(x for x in expected if x.endswith(' dev.csv'))
def key(r):return tuple(r[i] for i in ('seed','d','mix','env'))
with prior.open() as f:
    old={key(r):r for r in csv.DictReader(f) if r['kind']=='tag' and r['given']=='0' and r['noise']=='0'}
cols='ctrl pre sep graph switch ok after final own peer spill keep near far any links'.split()
n=0
with (b/'alignment/old.csv').open() as f:
    for r in csv.DictReader(f):
        if r['kind']!='tag' or r['gap']!='-1' or r['noise']!='0' or key(r) not in old:continue
        o=old[key(r)];n+=1
        for c in cols:assert o[c]==r[c],(key(r),c)
        assert r['writes']==o['updates']
assert n==112
print('tag regression',n,'rows,',len(cols)+1,'fields, zero mismatches')
