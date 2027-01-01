"""실제로 일어난 일을 센다. 그리고 되새김을 줄이면 정답을 얼마나 잃나. python3 count.py 첫시드 수 [소자]"""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent.parent; sys.path[:0]=[str(H_/'bioF7Q3Join')]
from join import *; import json
LJ.work.argtypes=[C.c_void_p,C.c_void_p]; B=dict(TAIL,own=2,readb=1,gate=.2,D=32)
WAY={'지금 (쉼 28)':((8,20),{}),'쉼 14':((4,10),{}),'쉼 7':((2,5),{}),'맡긴 것은 1/4만':((8,20),dict(skip=.75)),'맡긴 것은 안 함':((8,20),dict(skip=1))}
SZ={'단서 96':{},'단서 384':dict(A=384),'단서 1536':dict(A=1536)}
def work(m): o=np.zeros(4); LJ.work(m.p,o.ctypes.data); return o
def one(j):
    s,z,d=j; W=lm.qw.world(s,**SZ[z]); o={}
    for n,((a,b),k) in WAY.items():
        m=Join(W['A'],W['G'],s+1,d,**{**B,**k}).live(W['e1'],a).live([],b).live(W['e2'],max(1,a//4)).live([],max(1,b//5)); P=m.out(); ok=np.array([P[a_,g]==y for (a_,g,_),y in zip(W['Q'],W['y'])]); c=np.array(W['c']); E=len(W['e1'])+len(W['e2']); o[n]=[100*np.mean([ok[c==x].mean() for x in KIND]),*[100*ok[c==x].mean() for x in KIND],*(work(m)/E)]
    return z,o
def ex(j):
    s,d=j; r,kind,base,Q=world(s); o={}
    for n,((a,b),k) in WAY.items():
        t=[]; m0=Join(A,G,s+1,d,**{**B,**k}).live(base,a).live([],max(1,b*12//20))
        for a_,b_ in CE3:
            h={}
            for sc in ('changed','exception'):
                m=m0.copy(a_*7+b_)
                for ep in story(np.random.default_rng([s,a_,b_,0]),Q,sc,a_,b_,0): m.live(ep,1).live([],max(1,a//2))
                P=m.out(); h[sc]=np.array([P[q['q'],q['g']]==((q['v']+q['d'])%V if sc=='changed' else q['v']) for q in Q])
            t.append((h['changed']&h['exception']).mean())
        o[n]=100*np.mean(t)
    return o
if __name__=='__main__':
    lo,n=int(sys.argv[1]),int(sys.argv[2]); d=next(x for x in DEV if x.startswith(sys.argv[3] if len(sys.argv)>3 else 'FeFET')); R=pool(one,[(lo+i,z,d) for z in SZ for i in range(n)]); X=pool(ex,[(lo+i,d) for i in range(n*2)]); J={}
    for z in SZ:
        M={k:np.array([o[k] for w,o in R if w==z]) for k in WAY}
        for k in WAY: m=M[k].mean(0); q=M[k][:,0]-M[list(WAY)[0]][:,0]; print(f'{z:8s} {k:14s} 정답 {m[0]:.1f} ({q.mean():+.1f} ± {1.96*q.std(ddof=1)/n**.5:.1f}) 안 겪음 {m[2]:.1f} 못 들음 {m[5]:.1f} | 경험 하나에: 세포를 흐른 것 {m[6]:.1f} 고친 것 {m[7]:.1f} 공유 펄스 {m[8]:.1f} 직접 쓰기 {m[9]:.1f}',flush=True); J[z+'|'+k]=list(m)
    for k in WAY: x=np.array([o[k] for o in X]); print(f'예외와 변화 {k:14s} {x.mean():.1f} ({(x-np.array([o[list(WAY)[0]] for o in X])).mean():+.1f})')
    json.dump(J,open(Path(__file__).resolve().parent/f'counts_{lo}.json','w'),ensure_ascii=False)
