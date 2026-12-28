"""The circuits before this one, each living the same life. argv: which, seed, count. Each in a process of its own, since their modules share names."""
import sys, json, random, statistics as st
from pathlib import Path
B = Path(__file__).resolve().parent.parent; which,lo,N = sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
from concurrent.futures import ProcessPoolExecutor
def maker():
    if which == 'steady':
        sys.path.insert(0,str(B/'bioF7Q3Steady')); from steady import make; C = make('rough')
        return lambda A,G,s: C((7,21),(1,1),1,s,64)
    if which == 'bundle':
        sys.path.insert(0,str(B/'bioF7Q3Bundle')); from bundle import Bundle
        return lambda A,G,s: Bundle((7,21),(1,1),1,s,64)
    if which == 'drop':
        sys.path.insert(0,str(B/'bioF7Q3Drop')); import battery as b
        return lambda A,G,s: b.Local(A,G,64,s,**{**b.REAL,**b.ARMS['ref']})
from lifeworld import world1, drive1
def go(s):
    x = world1(s); inner = maker()(x['A'],x['G'],s); one = lambda v: str(next(iter(v))) if v else ()
    class W:
        def step(z, a=(), g=(), b=(), y=()): inner.step(a,g,b,y) if which == 'drop' else inner.step(*((one(a),one(g)) if a else ((),())),sorted(map(str,b)),sorted(map(str,y))) if a or b or y else inner.step()
        def nap(z, n=1): inner.nap(n) if which == 'drop' else [inner.nap() for _ in range(n)] if hasattr(inner,'nap') else inner.rest(1,s)
    m = W(); drive1(m,x['ep'],random.Random(s*7+2)); m.nap(2); X = {p:{(d,str(b),str(y)) for d,b,y in e} for p,e in x['T'].items()}; rd = lambda p: {tuple(q) for q in inner.read(p[0],p[1])} if which == 'drop' else {tuple(q) for q in inner.read(str(p[0]),str(p[1]))}
    r = {n:100*st.mean(rd(p) == X[p] for p in P) for n,P in x['kinds'].items()}; r['전체 평균'] = st.mean(r.values()); return r
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(go,range(lo,lo+N)))
    print(f'{which:8s}',' '.join(f"{q} {st.mean(r[q] for r in R):.1f} |" for q in R[0]),flush=True)
