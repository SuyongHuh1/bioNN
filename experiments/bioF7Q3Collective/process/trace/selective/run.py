"""python3 run.py BUILD dev|test OUT"""
import sys,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
build=Path(sys.argv[1]).resolve()
stage=sys.argv[2]
out=Path(sys.argv[3]).resolve()
out.mkdir(exist_ok=True,parents=True)
fields=['seed','d','arm','mode','start','transfer','positive','spill','cos','dz','active',
        'err','ratioErr','margin','ties','k1','k2','k3','k6','k16']
for p in ['one','two']:
    fields += [p+k for k in ('Pre','All','Same','Other','WX','WZ','RX','RZ','New','Keep')]

def run(i):
    with (here.parent/'forget/cuts.txt').open() as inp:
        raw=subprocess.check_output([build/'select',str(i),str(i+4)],stdin=inp)
    assert raw.count(b'\n')==144
    return raw
lo,n={'dev':(72001,4),'test':(72101,256)}[stage]
path=out/(stage+'.csv')
with path.open('wb') as f, ThreadPoolExecutor(max_workers=8) as tp:
    f.write((','.join(fields)+'\n').encode())
    for r in tp.map(run,range(lo,lo+n,4)):f.write(r)
print(path.name,hashlib.sha256(path.read_bytes()).hexdigest())
