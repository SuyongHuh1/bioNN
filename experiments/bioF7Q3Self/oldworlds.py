"""The worlds of before: Q3-Broad, then with the usualness. argv: seed, first lot"""
import sys; from pathlib import Path; T0 = Path(__file__).resolve().parent.parent; sys.path[1:1] = [str(T0/"bioF7Q3Odds")]; sys.path = [p for p in sys.path if not p.endswith("bioF7Q3Self")]; from odds import *; from life1 import *; from concurrent.futures import ProcessPoolExecutor; sys.path.append(str(T0/"bioF7Q3Self")); import tell; put5 = tell.put5
draw = load('lots3','bioF7Q3One/lots.py').draw; put5(fair=1); NEW = __import__('json').loads(sys.argv[3]); Q = dict(shake=0,fail=0); IDE = dict(form=1,even=2,whole=1,rho=0,offs=0,spread=0,**Q)
DEV = {'이상적':IDE,**{n:dict(form=1,even=2,whole=1)|dev(n,verify=3,**Q) for n in ('AlOx/HfO2',)}}
WORLD = {'무리 4, 맥락 8':{},'무리 32':dict(K=32),'무리 64, 단서 2048':dict(A=2048,K=64),'맥락 64':dict(A=256,G=64),'맥락 128':dict(A=256,G=128)}
def go(j): f,a = j; use('broad'); return life1(a) if f == 'life' else grow1(a) if f == 'lot' else sit(a)
def sit(j): n,s,k = j; x = SIT[n](s); t = {a:b for a,b in x['net'].items() if a in ('d1','d2','by')}; m = One(x['A'],x['G'],s,**{**t,**(ROUGH1 if 'fail' in x['net'] else {}),**k}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); t = Table(x['ep']); return r['new'],r['seen'],100*st.mean(t.new(*p) == e for p,e in x['new'])
ci = lambda x: f'{np.mean(x):+.2f} ± {1.96*np.std(x,ddof=1)/len(x)**.5:.2f}'
if __name__ == '__main__':
    lo,L = int(sys.argv[1]),int(sys.argv[2]); ex = ProcessPoolExecutor(__import__("os").cpu_count()); S = range(lo,lo+2)
    for w,W in WORLD.items():
        print(f"== {w} | 무제한 표 {st.mean(life1((s,{},'table',W))['전체 평균'] for s in S):.1f}",flush=True)
        for n,k in DEV.items():
            R = list(ex.map(go,[('life',(s,{**k,**x},'one',W)) for x in ({},NEW) for s in S])); a,b = R[:2],R[2:]; f = lambda g,q: st.mean(r[q] for r in g)
            print(f"  {n:16s} 평균 {f(a,'전체 평균'):.1f} → {f(b,'전체 평균'):.1f} | "+' '.join(f"{q} {f(a,q):.0f}→{f(b,q):.0f}" for q in ('겪은 것, 규칙','겪은 것, 두 가지','새 조합','예외, 셋 넘게','옮긴 단서, 겪음','옮긴 단서, 새 조합','비트')),flush=True)
    J = [(draw(i),5000+i) for i in range(L,L+40)]; F_ = np.array([bool(w['faces']) for w,_ in J])
    for n in ('이상적','AlOx/HfO2'):
        R = [np.array([(r['new'],r['seen'],r['비트']) for r in ex.map(go,[('lot',(w,{**DEV[n],**x},s)) for w,s in J],chunksize=2)]) for x in ({},NEW)]; d = R[1][:,0]-R[0][:,0]; print(f"뽑은 세계 40 | {n} 새 {R[0][:,0].mean():.1f} → {R[1][:,0].mean():.1f} 겪은 {R[0][:,1].mean():.1f} → {R[1][:,1].mean():.1f} | 짝 {ci(d)} 최악 {d.min():+.0f} | 두 얼굴 {ci(d[F_])} 아닌 곳 {ci(d[~F_])}",flush=True)
    for n in ('얼굴K4','얼굴K8'): R = list(ex.map(go,[('lot',(KEY[n],{**IDE,**x},s)) for x in ({},NEW) for s in range(lo,lo+6)])); print(n,f"{st.mean(r['new'] for r in R[:6]):.1f} → {st.mean(r['new'] for r in R[6:]):.1f}",flush=True)
