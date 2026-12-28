"""python3 run.py seed count [tests]"""
import os; os.environ['OMP_NUM_THREADS'] = '1'
from tests import *; from concurrent.futures import ProcessPoolExecutor; import time, json
def go(j): n,s = j; t = time.time(); r = TESTS[n](s); return n,s,r,time.time()-t
if os.environ.get('LINE'): from strict import strict; strict(float(os.environ['LINE']))      # diagnosis only: move the joining line
if os.environ.get('DEV') == 'real': IDEAL.update(REAL)      # AlOx/HfO2, writes that stop at the target
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); names = sys.argv[3].split(',') if len(sys.argv) > 3 else list(TESTS); out = HERE/(sys.argv[4] if len(sys.argv) > 4 else 'dev.json'); J = [(n,s) for n in names for s in range(lo,lo+N)]
    with ProcessPoolExecutor(2) as ex: got = defaultdict(list); [got[n].append((s,r,t)) for n,s,r,t in ex.map(go,J)]
    json.dump({n:[(s,[[*k,v] for k,v in r.items()]) for s,r,_ in g] for n,g in got.items()},open(out,'w'),ensure_ascii=False)
    for n in names:
        g = got[n]; print(f'\n== {n}. {TESTS[n].__doc__} ({len(g)} seeds, {st.mean(t for *_,t in g):.0f} s)'); L = list(dict.fromkeys(k[0] for k in g[0][1])); 
        for l in L: print(f'{l:44s}',' | '.join(f"{c} {np.mean([r[l,c] for _,r,_ in g]):.1f}" for c in dict.fromkeys(k[1] for k in g[0][1] if k[0] == l)))
