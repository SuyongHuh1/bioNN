"""The exams of Q3-Bundle, Steady and Core2 sat again on new seeds, by the circuits they were written for and by the one circuit. argv: which, seed, count."""
import sys, statistics as st, subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
B = Path(__file__).resolve().parent.parent; which,lo,N = sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); S = range(lo,lo+N)
if which == 'steady':
    sys.path.insert(0,str(B/'bioF7Q3Steady')); import run as r
    def f(j): k,s = j; return r.lie(('steady',s,512,.3,'rule'))[0] if k == 0 else r.lie(('steady',s,512,.3,'none'))[0] if k == 1 else r.turn(('steady',s,512))[0][1][0] if k == 2 else (lambda o: [o['예외',q] for q in (1,2,3,4)]+[o['보통',1]])(r.odd(('steady',s))[0])
elif which == 'bundle':
    sys.path.insert(0,str(B/'bioF7Q3Bundle')); import measure as r
    def f(j): k,s = j; o = r.one((s,*[(1024,8,4,.6,'rule',32,0),(4096,8,4,.6,'rule',32,0),(1024,8,64,.6,'rule',32,0),(64,128,4,.6,'rule',32,0),(1024,8,4,.6,'none',32,0)][k])); return [o['ok']['회로'],o['new'][0],o['bits']['bundle']/o['n'],o['bits']['csr']/o['n']]
elif which == 'core2':
    sys.path.insert(0,str(B/'bioF7Q3Core2')); import run as r
    def f(j): k,s = j; o = r.one((s,*[(0,0,0,0),(2,0,0,0),(4,0,0,0),(2,2,0,0),(2,0,.5,.1)][k])); return [o[a,q][0] for a in ('Core2','Core2x4','table') for q in (1,2,8)] if o else None
else:
    from exams import *; S = range(lo,lo+N)
    def f(j):
        k,s = j
        if k < 2: return [lie((s,.3,('rule','none')[k],{}))[0]]
        if k == 2: return list(turn((s,512,{})))
        if k == 3: return list(odd((s,{})))
        if k < 9: o = bundle((s,*[(1024,8,4,'rule',0),(4096,8,4,'rule',0),(1024,8,64,'rule',0),(64,128,4,'rule',0),(1024,8,4,'none',0)][k-4],{})); return [o['seen'],o['new'],o['bits'],o['index'],o['lived'],o['rel']]
        c = core2((s,*[(0,0,0,0),(2,0,0,0),(4,0,0,0),(2,2,0,0),(2,0,.5,.1)][k-9],{})); return [c[0],c[1],c[3]]
if __name__ == '__main__':
    K = dict(steady=4,bundle=5,core2=5,one=14)[which]
    names = dict(steady=['거짓 30% 규칙','거짓 30% 규칙 없음','바뀌고 한 번','예외 1·2·3·4번, 보통 1번'],bundle=['1024','4096','무리 64','맥락 128','규칙 없음'],core2=['±0','±2','±4','±2 ±2','±2 잡음 누락'])
    names['one'] = names['steady']+names['bundle']+names['core2']
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(f,[(k,s) for k in range(K) for s in S]))
    for k in range(K): g = [x if isinstance(x,list) else [x] for x in R[k*N:(k+1)*N] if x is not None]; print(f'{which:7s} {names[which][k]:22s}',' '.join(f'{st.mean(z):.1f}' for z in zip(*g)),f'({len(g)})',flush=True)
