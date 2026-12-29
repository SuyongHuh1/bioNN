"""Which rule costs what, on the first two of the old worlds. python3 split.py name=json ... (development seeds)"""
import sys; from pathlib import Path; T0 = Path(__file__).resolve().parent.parent; sys.path[1:1] = [str(T0/"bioF7Q3Odds")]; sys.path = [p for p in sys.path if not p.endswith("bioF7Q3Self")]; from odds import *; from life1 import *; from concurrent.futures import ProcessPoolExecutor; sys.path.append(str(T0/"bioF7Q3Self")); import tell; put5 = tell.put5
draw = load('lots3','bioF7Q3One/lots.py').draw; put5(); NEW = dict(fair=1); Q = dict(shake=0,fail=0); IDE = dict(form=1,even=2,whole=1,rho=0,offs=0,spread=0,**Q)
DEV = {'이상적':IDE,**{n:dict(form=1,even=2,whole=1)|dev(n,verify=3,**Q) for n in ('AlOx/HfO2',)}}
WORLD = {'무리 4, 맥락 8':{},'무리 32':dict(K=32),'무리 64, 단서 2048':dict(A=2048,K=64),'맥락 64':dict(A=256,G=64),'맥락 128':dict(A=256,G=128)}
def go(j): f,a = j; use('broad'); return life1(a) if f == 'life' else grow1(a) if f == 'lot' else sit(a)
def sit(j): n,s,k = j; x = SIT[n](s); t = {a:b for a,b in x['net'].items() if a in ('d1','d2','by')}; m = One(x['A'],x['G'],s,**{**t,**(ROUGH1 if 'fail' in x['net'] else {}),**k}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); t = Table(x['ep']); return r['new'],r['seen'],100*st.mean(t.new(*p) == e for p,e in x['new'])
ci = lambda x: f'{np.mean(x):+.2f} ± {1.96*np.std(x,ddof=1)/len(x)**.5:.2f}'

import json
if __name__ == '__main__':
    V_ = {a.split('=',1)[0]:json.loads(a.split('=',1)[1]) for a in sys.argv[1:]}
    with ProcessPoolExecutor(__import__("os").cpu_count()) as ex:
        J = [(n,w,s) for n in V_ for w in ('무리 4, 맥락 8','무리 32') for s in range(3)]; R = list(ex.map(go,[('life',(s,{**DEV['AlOx/HfO2'],**V_[n]},'one',WORLD[w])) for n,w,s in J]))
        L = [(draw(i),5000+i) for i in range(60)]; P = list(ex.map(go,[('lot',(w,{**DEV['AlOx/HfO2'],**V_[n]},s)) for n in V_ for w,s in L],chunksize=2))
    for x,n in enumerate(V_):
        print(f'{n:14s}',' | '.join(f"{w}: "+' '.join(f"{q} {st.mean(r[q] for (m,u,_),r in zip(J,R) if m == n and u == w):.0f}" for q in ('전체 평균','겪은 것, 규칙','새 조합','예외, 셋 넘게','바뀐 규칙, 겪음','바뀐 규칙, 새 조합','옮긴 단서, 겪음','옮긴 단서, 새 조합','늦게 온 단서, 겪음','비트')) for w in ('무리 4, 맥락 8','무리 32')),f"| 제비 60 새 {st.mean(r['new'] for r in P[60*x:60*x+60]):.1f} 겪은 {st.mean(r['seen'] for r in P[60*x:60*x+60]):.1f}",'| 짝',ci([r['new']-q['new'] for r,q in zip(P[60*x:60*x+60],P[:60])]),'| 두 얼굴',ci([r['new']-q['new'] for (w_,_),r,q in zip(L,P[60*x:60*x+60],P[:60]) if w_['faces']]),'아닌 곳',ci([r['new']-q['new'] for (w_,_),r,q in zip(L,P[60*x:60*x+60],P[:60]) if not w_['faces']]),flush=True)
