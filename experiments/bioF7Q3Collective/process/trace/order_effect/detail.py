"""Post-registration diagnostic replay. Original main rows must match byte for byte."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os,sys,subprocess
b=Path(sys.argv[1]).resolve()
out=b/'order'
def one(i):
    env=dict(os.environ, ORDER_DETAIL='1')
    env.pop('ORDER_AUDIT',None)
    with open('../forget/cuts.txt','rb') as f:
        p=subprocess.run([b/'q3order',str(i),str(i+4)],stdin=f,capture_output=True,env=env)
    if p.returncode:raise RuntimeError(p.stderr.decode()[-500:])
    assert p.stderr.count(b'\n')==8 and p.stdout.count(b'\n')==208
    return p.stdout,p.stderr
with (out/'test.csv').open('rb') as f:
    src=b''.join(row for row in f if row.split(b',',3)[1:3]==[b'0',b'noBB'])
with ThreadPoolExecutor(max_workers=8) as tp:
    res=list(tp.map(one,range(96101,96357,4)))
assert src==b''.join(x[0] for x in res)
head=b'seed,arm,n,separate,stable,different,over,old,old4,old3,new,new4,new3\n'
(out/'detail.csv').write_bytes(head+b''.join(x[1] for x in res))
print('primary replay matches all 13312 original rows')
