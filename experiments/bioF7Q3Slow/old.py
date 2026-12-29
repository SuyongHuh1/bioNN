"""The nine benchmarks of Q3-Bench again. python3 old.py name=json ... -- seed count tests"""
import sys, json, os; from tell import *; import tests, mem, numpy as np; from tests import *; from concurrent.futures import ProcessPoolExecutor
tests.fit = lambda f,Y,V,c,s,**k: np.zeros(len(c),int)-9; tests.GRID = {f:(lambda Y,V,c,**k: np.zeros(len(c),int)-9,[{}]) for f in GRID}
i = sys.argv.index('--'); SETS_ = dict(a.split('=',1) for a in sys.argv[1:i]); SETS_ = {k:json.loads(v) for k,v in SETS_.items()}
if os.environ.get('DEV') == 'real': mem.IDEAL.update(mem.REAL)
def go(j):
    n,t,s = j; k = dict(SETS_[n]); P_ = {x:k.pop(x) for x in list(k) if x in ('odds','part','fair','aim','echo','dim','later','age','stale','wow','calm_','gain','slow','base','g_','rate')}; put5(**P_); SET['broad'][2].update(k)
    return n,t,s,TESTS[t](s)
if __name__ == '__main__':
    lo,N,T = int(sys.argv[i+1]),int(sys.argv[i+2]),sys.argv[i+3].split(',')
    with ProcessPoolExecutor(__import__("os").cpu_count()) as ex: R = list(ex.map(go,[(n,t,s) for t in T for n in SETS_ for s in range(lo,lo+N)]))
    for n in SETS_: json.dump({t:[(s,[[*k,v] for k,v in r.items()]) for m,u,s,r in R if m == n and u == t] for t in T},open(f'/tmp/old_{n}.json','w'),ensure_ascii=False)
