"""The one life again: heavier wires, longer rest, other sizes."""
from life1 import *
def go(j):
    s,k,W_,rest = j; x = world1(s,**W_); X = {p:{(d,str(b),str(y)) for d,b,y in e} for p,e in x['T'].items()}; m = One(x['A'],x['G'],s,**{**ROUGH1,**k}); drive1(m,x['ep'],random.Random(s*7+2)); m.nap(rest); n = len(x['met']); r = [100*st.mean(m.read(*p) == X[p] for p in P) for P in x['kinds'].values() if P]; b = m.bits(); t = Table([(a,g,e) for a,g,e in x['ep']]); c = m.count()
    return st.mean(r),st.mean(100*st.mean((t.seen(*p) if p in x['met'] else t.new(*p)) == x['T'][p] for p in P) for P in x['kinds'].values() if P),sum(b.values())/n,index_bits(x['A'],x['G'],sum(len(x['T'][p]) for p in x['met']),len({(p[1],z) for p in x['met'] for z in x['T'][p]}))/n,c['켜짐'],c['굳음'],c['최저 전압'],c['못 들림']
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); P_ = [(f'배선 ρ {r}'+('' if f else ', 고정 문턱'),dict(rho=r,ref=f),{},2) for r in (.005,.02,.05,.1,.2) for f in (1,0)]+[(f'쉬는 밤 {e}',{},{},e) for e in (0,2,6,14)]+[('단서 4096',{},dict(A=4096),2),('단서 4096, 밤 14',{},dict(A=4096),14),('무리 16',{},dict(K=16),2),('무리 32',{},dict(K=32),2),('단서 256, 맥락 16',{},dict(A=256,G=16),2),('단서 256, 맥락 64',{},dict(A=256,G=64),2)]
    ex = ProcessPoolExecutor(2); it = ex.map(go,[(s,k,w,e) for _,k,w,e in P_ for s in range(lo,lo+N)])
    for i,(n,*_) in enumerate(P_): z = [st.mean(q) for q in zip(*[next(it) for _ in range(N)])]; print(f'{n:22s} 열 가지 평균 {z[0]:5.1f} (표 {z[1]:5.1f}) | 비트 {z[2]:5.1f} (이상적 색인 {z[3]:.1f}) | 켜진 {z[4]:.0f} 굳은 {z[5]:.1f} | 최저 전압 {z[6]:.2f} 못 들린 답 {z[7]:.0f}',flush=True)
