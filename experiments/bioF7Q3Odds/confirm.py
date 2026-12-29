"""The worlds of before: Q3-Broad, then with the usualness. argv: seed, first lot"""
from odds import *; from life1 import *
draw = load('lots3','bioF7Q3One/lots.py').draw; put(0,0); NEW = dict(odds=.02,part=3); Q = dict(shake=0,fail=0); IDE = dict(form=1,even=2,whole=1,rho=0,offs=0,spread=0,**Q)
DEV = {'이상적':IDE,**{n:dict(form=1,even=2,whole=1)|dev(n,verify=3,**Q) for n in ('AlOx/HfO2','Knowm W (PCB)')}}
WORLD = {'무리 4, 맥락 8':{},'무리 32':dict(K=32),'무리 64, 단서 2048':dict(A=2048,K=64),'맥락 64':dict(A=256,G=64),'맥락 128':dict(A=256,G=128)}
def go(j): f,a = j; use('broad'); return life1(a) if f == 'life' else grow1(a) if f == 'lot' else sit(a)
def sit(j): n,s,k = j; x = SIT[n](s); t = {a:b for a,b in x['net'].items() if a in ('d1','d2','by')}; m = One(x['A'],x['G'],s,**{**t,**(ROUGH1 if 'fail' in x['net'] else {}),**k}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); t = Table(x['ep']); return r['new'],r['seen'],100*st.mean(t.new(*p) == e for p,e in x['new'])
ci = lambda x: f'{np.mean(x):+.2f} ± {1.96*np.std(x,ddof=1)/len(x)**.5:.2f}'
if __name__ == '__main__':
    lo,L = int(sys.argv[1]),int(sys.argv[2]); ex = ProcessPoolExecutor(2); S = range(lo,lo+4)
    for w,W in WORLD.items():
        print(f"== {w} | 무제한 표 {st.mean(life1((s,{},'table',W))['전체 평균'] for s in S):.1f}",flush=True)
        for n,k in DEV.items():
            R = list(ex.map(go,[('life',(s,{**k,**x},'one',W)) for x in ({},NEW) for s in S])); a,b = R[:4],R[4:]; f = lambda g,q: st.mean(r[q] for r in g)
            print(f"  {n:16s} 평균 {f(a,'전체 평균'):.1f} → {f(b,'전체 평균'):.1f} | "+' '.join(f"{q} {f(a,q):.0f}→{f(b,q):.0f}" for q in ('겪은 것, 규칙','겪은 것, 두 가지','새 조합','예외, 셋 넘게','옮긴 단서, 겪음','옮긴 단서, 새 조합','비트')),flush=True)
    J = [(draw(i),5000+i) for i in range(L,L+60)]; F_ = np.array([bool(w['faces']) for w,_ in J])
    for n in ('이상적','AlOx/HfO2'):
        R = [np.array([(r['new'],r['seen'],r['비트']) for r in ex.map(go,[('lot',(w,{**DEV[n],**x},s)) for w,s in J],chunksize=2)]) for x in ({},NEW)]; d = R[1][:,0]-R[0][:,0]; print(f"뽑은 세계 60 | {n} 새 {R[0][:,0].mean():.1f} → {R[1][:,0].mean():.1f} 겪은 {R[0][:,1].mean():.1f} → {R[1][:,1].mean():.1f} | 짝 {ci(d)} 최악 {d.min():+.0f} | 두 얼굴 {ci(d[F_])} 아닌 곳 {ci(d[~F_])}",flush=True)
    for n in ('얼굴K4','얼굴K8'): R = list(ex.map(go,[('lot',(KEY[n],{**IDE,**x},s)) for x in ({},NEW) for s in range(lo,lo+6)])); print(n,f"{st.mean(r['new'] for r in R[:6]):.1f} → {st.mean(r['new'] for r in R[6:]):.1f}",flush=True)
    R = list(ex.map(go,[('sit',(n,s,x)) for x in ({},NEW) for n in SIT for s in S[:3]])); C_ = [Counter(),Counter()]; V = lambda z: '무너짐' if z[0] < 60 and z[2] < 5 else '버팀' if z[2]-z[0] <= 5 else '약해짐' if z[2]-z[0] <= 20 else '무너짐'; h = len(SIT)*3
    for i,n in enumerate(SIT):
        z = [[st.mean(q) for q in zip(*R[o+3*i:o+3*i+3])] for o in (0,h)]; [c.update([V(y)]) for c,y in zip(C_,z) if not n.startswith('두 얼굴')]; print(f'{n:30s} 새 {z[0][0]:5.1f} → {z[1][0]:5.1f} 겪은 {z[0][1]:5.1f} → {z[1][1]:5.1f} {V(z[1])}')
    print(*map(dict,C_))
