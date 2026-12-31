"""Why the made worlds were lost: one part at a time, development seeds 100-107."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *
b=dict(race=1,margin=1.5,own=2); S={'Q3-Vec':{},'Vec, 24 cells':dict(D=24),'Vec + contact':dict(own=2),'Vec + race':dict(race=1,margin=1.5),'Join 48':b,'Join 24':dict(b,D=24),'Join 48, slower':dict(b,lr=.06),'Join 48, m2.5':dict(b,margin=2.5),'Join 48, let 2':dict(b,sureg=2.),'Join 48, no pseudo age':dict(b,age=0),'Join 48, less leak':dict(b,ud=.03,wd=.03,co=.03)}
def f(j):
    k,s=j; W=lm.make(k,s); o={}
    for d in DEV[1:]:
        for n,c in S.items(): m=Join(W['A'],W['G'],s+1,d,**c); m.live(W['e1'],8).live([],20).live(W['e2'],2).live([],4); o[d,n]=lm.score(W,m.out())
    return k,o
R=pool(f,[(k,100+i) for k in ('same','traits','face') for i in range(8)])
for d in DEV[1:]:
    print(d,'  (unlived, exception, unheard)')
    for n in S: print(f'   {n:24s}'+' | '.join(f'{k} '+' '.join(f'{v:5.1f}' for v in np.mean([[o[d,n][i] for i in (1,2,4)] for q,o in R if q==k],0)) for k in ('same','traits','face')),flush=True)
