"""Eight devices live the one life. Then resistance, wire, spread; then a hundred worlds by lot. argv: seed, first lot"""
from device import *; from life1 import *
draw = load('lots3','bioF7Q3One/lots.py').draw; N = list(RAW)
Q = dict(shake=0,fail=0)
def go(j): w,f,a = j; use(w); return life1(a) if f == 'life' else grow1(a)
ci = lambda x: f'{np.mean(x):+.2f} ± {1.96*np.std(x,ddof=1)/len(x)**.5:.2f}'
if __name__ == '__main__':
    lo,L = int(sys.argv[1]),int(sys.argv[2]); ex = ProcessPoolExecutor(2); S = range(lo,lo+6); S4 = range(lo,lo+4); st_ = lambda g,q: st.mean(r[q] for r in g)
    lives = lambda w,k,S,W={}: list(ex.map(go,[(w,'life',(s,{**k,**Q},'one',W)) for s in S])); IDE = dict(rho=0,offs=0,spread=0)
    print('== 한 삶 (시드 6): 평균 / 겪은 규칙 / 두 가지 / 예외 / 새 / 이사 겪음 / 비트 / 켜진 세포')
    show = lambda n,g: print(f'{n:34s}',' '.join(f'{st_(g,q):6.1f}' for q in ('전체 평균','겪은 것, 규칙','겪은 것, 두 가지','예외, 셋 넘게','새 조합','옮긴 단서, 겪음','비트','켜진 세포')),flush=True)
    show('Q3-Trim, 이상적',lives('trim',IDE,S)); show('새 걸음, 이상적',lives('device',IDE,S)); print('무제한 표',round(st.mean(life1((s,{},'table',{}))['전체 평균'] for s in S),1))
    for v,k in (('그냥 쓰기',{}),('스스로 멈추는 쓰기',dict(verify=3)),('멈춤, 소자차 30%',dict(verify=3,d2d=.3)),('멈춤, 꺼진 전류 안 뺌',dict(verify=3,raw=1))): [show(f'{v} | {n}',lives('device',dev(n,**k),S)) for n in N]
    print('== AlOx/HfO2, 멈추는 쓰기, 하나씩 밀기 (시드 4)')
    for n,k in [(f'Ron {r:.0e}',dict(Ron=r)) for r in (2e3,5e3,1e4,2e4,1e5,1e6,1e7,1e8,3e8)]+[(f'줄 {l}Ω',dict(line=l)) for l in (100,1000,2000)]+[(f'펄스 흔들림 {c:.0%}',dict(c2c=c)) for c in (.02,.08,.1,.15)]+[(f'{l}단계',dict(lev=l)) for l in (8,16,100)]: show(n,lives('device',dev('AlOx/HfO2',verify=3,**k),S4))
    for n,W in (('단서 4096',dict(A=4096)),('무리 32',dict(K=32)),('맥락 64',dict(A=256,G=64))): show(n+' 이상적',lives('device',IDE,S4[:3],W)); show(n+' AlOx',lives('device',dev('AlOx/HfO2',verify=3),S4[:3],W)); show(n+' EpiRAM',lives('device',dev('EpiRAM (SiGe)',verify=3),S4[:3],W))
    J = [(draw(i),5000+i) for i in range(L,L+100)]; R = {}
    for v,w,k in (('Trim','trim',{}),('새 걸음, 이상적','device',{}),('AlOx 멈춤','device',dev('AlOx/HfO2',verify=3)),('Knowm 멈춤','device',dev('Knowm W (PCB)',verify=3)),('AlOx 그냥','device',dev('AlOx/HfO2'))):
        R[v] = np.array([(r['new'],r['seen'],r['비트']) for r in ex.map(go,[(w,'lot',(x,k,s)) for x,s in J],chunksize=2)]); d = R[v][:,0]-R['Trim'][:,0]; print(f"뽑은 세계 100 | {v:14s} 새 {R[v][:,0].mean():.1f} 겪은 {R[v][:,1].mean():.1f} 비트 {np.median(R[v][:,2]):.0f} | Trim과 짝 {ci(d)} 최악 {d.min():+.0f}",flush=True)
