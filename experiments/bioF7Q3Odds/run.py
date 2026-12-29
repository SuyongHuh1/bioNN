"""ODDS=.02 PART=3 [DEV=real] python3 run.py seed count tests out.json"""
import os, sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Bench')); import tests, mem; from odds import *
from tests import *; from concurrent.futures import ProcessPoolExecutor; import json, time
mem.H_ = O_; put(float(os.environ.get('ODDS','.02')),int(os.environ.get('PART','3')))
old_bits = mem.Mem.bits; mem.Mem.bits = lambda m: old_bits(m)+(6*m.m.count()['줄'] if SET['broad'][2]['odds'] else 0)      # one number of six bits on every line
if os.environ.get('DEV') == 'real': mem.IDEAL.update(mem.REAL)
if os.environ.get('LEAN'): tests.fit = lambda f,Y,V,c,s,**k: np.zeros(len(c),int)-9; tests.GRID = {f:(lambda Y,V,c,**k: np.zeros(len(c),int)-9,[{}]) for f in GRID}      # the rivals are already measured
def go(j): n,s = j; r = TESTS[n](s); return n,s,r
if __name__ == '__main__':
    lo,N,names = int(sys.argv[1]),int(sys.argv[2]),sys.argv[3].split(','); got = defaultdict(list)
    with ProcessPoolExecutor(2) as ex: [got[n].append((s,r)) for n,s,r in ex.map(go,[(n,s) for n in names for s in range(lo,lo+N)])]
    if len(sys.argv) > 4: json.dump({n:[(s,[[*k,v] for k,v in r.items()]) for s,r in g] for n,g in got.items()},open(sys.argv[4],'w'),ensure_ascii=False)
    for n in names:
        for k in got[n][0][1]:
            if k[1][:2] == '회로': print(n,k[0]+k[1][2:],round(float(np.mean([r[k] for _,r in got[n]])),1))
