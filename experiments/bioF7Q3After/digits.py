"""Digits only, one flaw of the device taken away at a time. python3 digits.py out.json seed count name:base:flaw ..."""
import sys, json, os; from tell import *; import tests, mem, numpy as np; from tests import *; from concurrent.futures import ProcessPoolExecutor
tests.fit = lambda f,Y,V,c,s,**k: np.zeros(len(c),int)-9; tests.GRID = {f:(lambda Y,V,c,**k: np.zeros(len(c),int)-9,[{}]) for f in GRID}; tests.SETS = {}
ID = dict(mem.IDEAL); RE = dict(mem.REAL); G_ = dict(drop=('rho','rhow'),pulse=('lev','nu','nd','skew','c2c','verify'),off=('off','d2d'),thr=('spread','offs'),leak=('tau',))
KEEP = []; M0 = tests.Mem
def Mem_(*a,**k): m = M0(*a,**k); KEEP.append(m); return m
tests.Mem = Mem_
def volt(m): v = (C.c_double*16)(); L5.count(m.m.m,v); return [v[13],v[14]]
def go(j):
    c,t,s = j; n,b,f = c.split(':'); L5.sagmode(0 if f == 'race' else 1,1); d = ID if n == 'ideal' else {**ID,**{k:v for k,v in RE.items() if k not in G_.get(f,())}}
    mem.IDEAL.clear(); mem.IDEAL.update({**{'rho':0,'offs':0,'spread':0},**d}); KEEP.clear(); put5(fair=1,base=float(b)); SET['broad'][2].update(span=float(f[4:]) if f.startswith('span') else 12); r = TESTS[t](s); x = [v for k,v in r.items() if k[1].startswith('회로') and ('MNIST' in k[0] or '손글씨' in k[0] or (t == '8' and '목록' not in k[0])) and '비트' not in k[0]]; return c,t,s,float(np.mean(x)),[volt(m) for m in KEEP]
if __name__ == '__main__':
    J = [(c,t,s) for c in sys.argv[4:] for t in '78' for s in range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3]))]
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        R = []
        for x in ex.map(go,J): R.append(x); print(*x,flush=True); json.dump(R,open(sys.argv[1],'w'),ensure_ascii=False)
