"""A finer race: the charge grows with the time between the two arrivals. development seeds."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *
b=dict(race=1,margin=1.5,own=2); r=dict(race=2,own=2); S={'Q3-Vec':{},'Join 48':b,'timed .25':dict(r,half=.25),'timed .15':dict(r,half=.15),'timed .15 gate .2':dict(r,half=.15,gate=.2),'timed .25 gate .15':dict(r,half=.25,gate=.15),'timed .15, 24':dict(r,half=.15,D=24),'timed .25, 24':dict(r,half=.25,D=24)}
def f(j):
    k,s=j; W=lm.make(k,s); o={}
    for d in DEV[1:]:
        for n,c in S.items(): m=Join(W['A'],W['G'],s+1,d,**c); m.live(W['e1'],8).live([],20).live(W['e2'],2).live([],4); o[d,n]=lm.score(W,m.out())
    return k,o
R=pool(f,[(k,100+i) for k in ('same','traits','face') for i in range(8)])
for d in DEV[1:]:
    print(d,'  (unlived, exception, unheard)')
    for n in S: print(f'   {n:24s}'+' | '.join(f'{k} '+' '.join(f'{v:5.1f}' for v in np.mean([[o[d,n][i] for i in (1,2,4)] for q,o in R if q==k],0)) for k in ('same','traits','face')),flush=True)

from search import run
run(S,devs=DEV[1:])
