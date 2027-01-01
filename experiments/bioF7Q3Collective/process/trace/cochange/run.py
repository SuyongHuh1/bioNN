"""python3 run.py BUILD FILE SEED N ROWS_PER_SEED HEADER OUT"""
import sys, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
build,name,seed,n,rows,header,out=sys.argv[1:]
seed,n,rows=map(int,(seed,n,rows))
out=Path(out)
out.parent.mkdir(exist_ok=True,parents=True)
assert n%4==0
def run(i):
    with (here.parent/'forget/cuts.txt').open() as inp:
        raw=subprocess.check_output([Path(build).resolve()/name,str(i),str(i+4)],stdin=inp)
    assert raw.count(b'\n')==4*rows
    return raw
with out.open('wb') as f, ThreadPoolExecutor(max_workers=8) as tp:
    f.write((header+'\n').encode())
    for r in tp.map(run,range(seed,seed+n,4)):f.write(r)
print(out.name,hashlib.sha256(out.read_bytes()).hexdigest())
