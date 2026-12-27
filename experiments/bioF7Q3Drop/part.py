"""Each place where current flows, pushed alone until it breaks. rho: driver over one contact. leak: idle contact over a live one."""
from battery import *
W = ['기준','단서 30%가 무리를 옮김','맥락에 따라 무리가 다름','예외 10%']
def run(j):
    n,s,kw = j; x = SIT[n](s); m = Local(x['A'],x['G'],x['width'],s,**{**x['net'],**kw}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); hit = lambda P: 100*sum(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P)/len(P)
    T = [m_ for m_ in (L.when(m.m,int(a),int(g)) for (a,g),_ in x['seen']+x['new']) if m_ < 1e8]; return hit(x['seen']),hit(x['new']),st.mean(T) if T else 0,L.widest(m.m,0),L.widest(m.m,1)
def table(rows, S, W=W):
    J = [(n,s,kw) for _,kw in rows for n in W for s in S]
    with ProcessPoolExecutor(2) as ex: Z = iter(list(ex.map(run,J)))
    print(' '*26+''.join(f'{n[:11]:>16s}' for n in W)+'   답하는 틱 | 가지에 최대, 묶음에 최대')
    for name,_ in rows:
        R = [[next(Z) for _ in S] for _ in W]; f = lambda r,k: st.mean(z[k] for z in r); print(f'{name:26s}'+''.join(f'{f(r,0):9.1f}/{f(r,1):5.1f} ' for r in R),f' {f(R[0],2):6.1f} | {max(z[3] for r in R for z in r)}, {max(z[4] for r in R for z in r)}',flush=True)
if __name__ == '__main__':
    S = range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])); P = {1:'묶기',2:'답하기',4:'쓰기',8:'묶음 줄'}
    print('겪은 것/새 조합'); table([('강하 없음',dict(volt=1))]+[(f'{P[p]} ρ={r}',dict(volt=1,rho=r,part=p)) for p,R in ((1,(.003,.01,.03)),(2,(.05,.15,.5)),(4,(.1,.3,1)),(8,(.01,.05,.3))) for r in R]+[(f'새는 접점 {l} (묶음 줄)',dict(volt=1,rho=.001,part=8,leak=l)) for l in (.001,.01,.05)]+[(f'새는 접점 {l} (답하기)',dict(volt=1,rho=.02,part=2,leak=l)) for l in (.01,.1,1)],S)
