"""One sheet for the circuit in use (Q3-Tell, fair=1), everything measured again on fresh seeds. python3 spec.py bench|life|lots|sit first [n]"""
import sys, os, json, pickle; from pathlib import Path; T0 = Path(__file__).resolve().parent.parent; part,lo = sys.argv[1],int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 3
from concurrent.futures import ProcessPoolExecutor
if part == 'bench':
    from tell import *; import tests, mem; from tests import *
    tests.fit = lambda f,Y,V,c,s,**k: np.zeros(len(c),int)-9; tests.GRID = {f:(lambda Y,V,c,**k: np.zeros(len(c),int)-9,[{}]) for f in GRID}; ID = dict(mem.IDEAL); so_ = T_/'libworkhurt.so'
    if not so_.exists(): (T_/'h_.cpp').write_text((T_.parent/'bioF7Q3Bench'/'hurt.cpp').read_text().replace('../bioF7Q3Broad/broad.cpp','work.cpp')); subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',str(so_),str(T_/'h_.cpp')],check=True)      # killing devices, built for this circuit
    Lh = C.CDLL(str(so_)); Lh.hurt.argtypes = [C.c_void_p,C.c_float,C.c_int]; mem.Mem.hurt = lambda s,p,seed=0: (Lh.hurt(s.m.m,p,seed),s)[1]; DV = {'이상적':{},'AlOx':mem.REAL,'EpiRAM':dict(form=1,even=2,whole=1,**broad.dev('EpiRAM (SiGe)',verify=3))}
    def go(j): d,t,s = j; mem.IDEAL.clear(); mem.IDEAL.update({**ID,**DV[d]}); put5(fair=1); return d,t,s,TESTS[t](s)
    if __name__ == '__main__':
        ks = sorted(TESTS,key=lambda x: str(x)); J = [(d,t,lo+i) for t in ks for d in DV for i in range(N)]; o = {}
        with ProcessPoolExecutor(os.cpu_count()) as ex:
            for d,t,s,r in ex.map(go,J):
                for (line,who),v in r.items():
                    if who == '회로': o.setdefault((t,line),{}).setdefault(d,[]).append(v)
        for (t,line),v in o.items(): print(t,'|',line,'|',' | '.join(f"{np.nanmean(v.get(d,[np.nan])):.1f} ({np.nanstd(v.get(d,[np.nan]),ddof=1):.1f})" for d in DV),flush=True)
else:
    sys.path[1:1] = [str(T0/"bioF7Q3Odds")]; sys.path = [p for p in sys.path if not p.endswith("bioF7Q3Work")]; from odds import *; from life1 import *; sys.path.append(str(T0/"bioF7Q3Work")); import tell; put5 = tell.put5; draw = load('lots3','bioF7Q3One/lots.py').draw; put5(fair=1); Q = dict(shake=0,fail=0)
    IDE = dict(form=1,even=2,whole=1,rho=0,offs=0,spread=0,**Q)
    WORLD = {'무리 4, 맥락 8':{},'무리 32':dict(K=32),'무리 64, 단서 2048':dict(A=2048,K=64),'맥락 64':dict(A=256,G=64),'맥락 128':dict(A=256,G=128)}
    D8 = {'이상적':IDE,**{n:dict(form=1,even=2,whole=1)|dev(n,verify=3,**Q) for n in RAW}}
    def sit(j): n,s,k = j; x = SIT[n](s); t = {a:b for a,b in x['net'].items() if a in ('d1','d2','by')}; m = One(x['A'],x['G'],s,**{**t,**(ROUGH1 if 'fail' in x['net'] else {}),**k}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); t = Table(x['ep']); return r['new'],r['seen'],100*st.mean(t.new(*p) == e for p,e in x['new'])
    def go(j): f,a = j; use('broad'); return life1(a) if f == 'life' else grow1(a) if f == 'lot' else sit(a)
    V = lambda z: '무너짐' if z[0] < 60 and z[2] < 5 else '버팀' if z[2]-z[0] <= 5 else '약해짐' if z[2]-z[0] <= 20 else '무너짐'
    if __name__ == '__main__':
        ex = ProcessPoolExecutor(os.cpu_count()); S = range(lo,lo+N)
        if part == 'life':
            for w,W in WORLD.items():
                R = list(ex.map(go,[('life',(s,{},'table',W)) for s in S]+[('life',(s,k,'one',W)) for k in D8.values() for s in S])); print('==',w,'| 무제한 표',round(st.mean(r['전체 평균'] for r in R[:N]),1),flush=True)
                for i,n in enumerate(D8): g = R[N*(i+1):N*(i+2)]; print(f'  {n:16s}',' | '.join(f"{q} {st.mean(r[q] for r in g):.1f}" for q in g[0]),flush=True)
        if part == 'lots':
            J = [(draw(i),5000+i) for i in range(lo,lo+N)]; F_ = np.array([bool(w['faces']) for w,_ in J])
            for n in ('이상적','AlOx/HfO2','Knowm W (PCB)'): r = list(ex.map(go,[('lot',(w,D8[n],s)) for w,s in J],chunksize=2)); x = np.array([q['new'] for q in r]); print(n,'새',x.mean().round(1),'중앙',np.median(x).round(1),'최악',x.min().round(1),'| 겪은',round(st.mean(q['seen'] for q in r),1),'| 두 얼굴',x[F_].mean().round(1),'아닌 곳',x[~F_].mean().round(1),'| 비트',round(st.mean(q['비트'] for q in r),1),list(r[0]),flush=True)
            for n in ('얼굴K4','얼굴K8'): print(n,[round(st.mean(r['new'] for r in ex.map(go,[('lot',(KEY[n],D8[d],s)) for s in range(lo,lo+6)])),1) for d in ('이상적','AlOx/HfO2')],flush=True)
        if part == 'sit':
            for d in ('이상적','AlOx/HfO2'):
                R = list(ex.map(go,[('sit',(n,s,D8[d])) for n in SIT for s in S])); c = Counter(); print('==',d)
                for i,n in enumerate(SIT): z = [st.mean(q) for q in zip(*R[N*i:N*i+N])]; c.update([V(z)]); print(f'{n:30s} 새 {z[0]:5.1f} 겪은 {z[1]:5.1f} 표 {z[2]:5.1f} {V(z)}')
                print(dict(c),flush=True)
