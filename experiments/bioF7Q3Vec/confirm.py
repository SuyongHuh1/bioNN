"""확인 시험을 다시 돌린다. python3 confirm.py relation|vector|life|news|device|spill [시드 수]. 표는 다시 내기만 하고 저장된 csv를 덮지 않는다."""
import sys, os; ARG=sys.argv[1:]; sys.argv=['x']
from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, warnings; warnings.filterwarnings('ignore'); part=ARG[0]; N=int(ARG[1]) if len(ARG)>1 else 20
def pool(f,J):
    with ProcessPoolExecutor(os.cpu_count()) as ex: return list(ex.map(f,J))
def eight(R):
    for w in dict.fromkeys(r[0] for r in R):
        print(w)
        for m in R[0][2]: print(f'  {m:18s}'+''.join(f'{v:9.1f}' for v in np.nanmean([o[m] for x,_,o in R if x==w],0)),flush=True)
if __name__=='__main__':
    if part=='relation':
        import relmap2 as r; M=['fixed/reset@5','anchor/reset@5','anchor/carry@5','anchor/loo@5@0@1@0.65']
        for w in ({},{'lived':.35},{'K':24},{'noise':.2},{'lived':.25}): print(w); r.show(r.table(['same','perm','none'],range(9200,9200+N),wit=1.2,modes=M,w=w))
    if part=='vector':
        import vecmem as v
        for w in ({},{'lived':.35}):
            T=v.table(['same','face','traits','perm','none'],range(9300,9300+N),{'vec48':dict(D=48,decay=.06),'vec8':dict(D=8,decay=.06)},wk=w,ref=True); print(w)
            for k in dict.fromkeys(x[0] for x in T): print(k,{m:np.nanmean([x[1][m][0] for x in T if x[0]==k]).round(1) for m in T[0][1]})
    if part=='life':
        import lifemix as l, eight as e; C={'new':dict(let=.65),'new, 24 cells':dict(let=.65,D=24)}; l.show(l.table(['same','traits','face'],range(9400,9400+N),C)); eight(pool(e.eight,[(w,1450000+i,C) for w in e.WORLD for i in range(N)]))
    if part=='news':
        import newsmix as n, eight2 as e; Y=dict(kind='rel',yield_=True,dn=1/6,up=1/12); C={'before':{},'new':Y,'new, 24 cells':dict(Y,D=24)}
        for w in ({},dict(calm=True)): print(w); n.brief(n.table(['same','traits','face'],range(9500,9500+N),C,w))
        eight(pool(e.f,[(w,1460000+i,C) for w in e.WORLD for i in range(N)]))
    if part in ('device','spill'):
        import devcheck as d; J=[('made',k,9600+i) for i in range(N) for k in ('same','traits','face')]+[('repo',w,1470000+i) for i in range(N) for w in d.WORLD]; J=[(p,w,s-9600+9700 if p=='made' else s+20000,d.SPILL) for p,w,s in J] if part=='spill' else J; R=[x for r in pool(d.f,J) for x in r]
        for k in dict.fromkeys((x[1],x[3],x[4]) for x in R): print(*k,np.nanmean([x[5:] for x in R if (x[1],x[3],x[4])==k],0).round(1))
