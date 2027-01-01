"""python3 return_run.py BUILD dev|test OUT"""
from pathlib import Path
import sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
here=Path(__file__).resolve().parent
build=Path(sys.argv[1]).resolve()
stage=sys.argv[2]
out=Path(sys.argv[3]).resolve()
out.mkdir(exist_ok=True,parents=True)
fields='seed d arm mode start transfer transferAll rank rank6 change change6 afterFirst afterLast sameMean'.split()
for p in ('one','two'):
    for k in ('1','6'):
        fields += [p+k+x for x in 'Pre All Same Other WX WZ RX RZ New Keep Opp Ties Mean'.split()]

def run(i):
    with (here.parent/'forget/cuts.txt').open() as inp:
        raw=subprocess.check_output([build/'return',str(i),str(i+4)],stdin=inp)
    assert raw.count(b'\n')==112
    return raw
lo,n={'dev':(73001,4),'test':(73101,256)}[stage]
path=out/('return-'+stage+'.csv')
with path.open('wb') as f, ThreadPoolExecutor(max_workers=8) as tp:
    f.write((','.join(fields)+'\n').encode())
    for r in tp.map(run,range(lo,lo+n,4)):f.write(r)
print(path.name,sha256(path.read_bytes()).hexdigest())
