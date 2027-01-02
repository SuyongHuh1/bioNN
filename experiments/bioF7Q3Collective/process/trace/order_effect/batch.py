"""Keep the 24 per-seed bit-substitution diagnostic comparisons separate."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import os, subprocess, sys
b,name,start,n,rows,fields,out=sys.argv[1:]
start,n,rows=int(start),int(n),int(rows)
out=Path(out)
diag=out.with_name(out.stem+'-audit.csv')
assert n%4==0
def run(i):
    with open('../forget/cuts.txt','rb') as f:
        p=subprocess.run([Path(b)/name,str(i),str(i+4)],stdin=f,capture_output=True,
                         env=dict(os.environ,ORDER_AUDIT='1'))
    if p.returncode:raise RuntimeError(p.stderr.decode()[-500:])
    assert p.stdout.count(b'\n')==4*rows and p.stderr.count(b'\n')==64
    return p.stdout,p.stderr
with ThreadPoolExecutor(max_workers=8) as tp, out.open('wb') as data, diag.open('wb') as aux:
    data.write((fields+'\n').encode())
    aux.write(b'seed,d,mix,arm,pre,sep0,graph,n,separate,immediate,delayed,separateDelayed,nCtrl,high32,mag,maxJ32,maxJ64,drift\n')
    for a,bits in tp.map(run,range(start,start+n,4)):
        data.write(a)
        aux.write(bits)
for k in [out,diag]:print(k.name,sha256(k.read_bytes()).hexdigest())
