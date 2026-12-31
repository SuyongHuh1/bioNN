"""8번 확인. python3 circcheck.py 결과.csv [시드 수]"""
import sys, os; ARG=sys.argv[1:]; sys.argv=['x']
from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
import circ, numpy as np, pandas as pd, warnings; from concurrent.futures import ProcessPoolExecutor
REAL=dict(err='exact',vos=.12,vg=.05,slip=.1,own=True,free=1.2); CFG={'formula':dict(err='exact'),'circuit':REAL}; DEVS=('FeFET (HZO)','AlOx/HfO2','EpiRAM (SiGe)'); C=['lived','unlived','exception','news heard','news unheard']
def f(job):
    part,n,s=job
    if part=='made': W=circ.lm.make(n,s); sc=lambda P:circ.lm.score(W,P)
    else:
        v=circ.WORLD[n]; W=circ.lm.qw.real(s,**v) if 'name' in v else circ.lm.qw.world(s,**v); K=circ.cats(W); ex=[(a,g,W['Z'][a,g]) for a,g,k in W['Q'] if k=='예외']      # every cell counts; exceptions only where the world names them
        def sc(P): r=[100*(P==W['Z'])[k].mean() if k.any() else np.nan for k in K]; r[2]=100*np.mean([P[a,g]==y for a,g,y in ex]) if ex else np.nan; return r
    o=[]
    for d in DEVS:
        o.append([part,n,s,d,'Q3',*sc(circ.dm.q3dev(W,d)),np.nan])
        for m,k in CFG.items(): z=circ.run(W,d,**k); o.append([part,n,s,d,m,*sc(z.out()),z.nw/(z.u.size+2*z.W.size)])
    return o
def ci(z): z=z.dropna(); return '-' if len(z)<2 else f'{z.mean():+.1f}±{1.96*z.std()/len(z)**.5:.1f}'
def report(d):
    d=d.copy(); d['all']=d[C].mean(axis=1); T=C+['all']; real=['버섯','콩 병해','손글씨 숫자','동물원']
    for n,q in (('여덟 세계',d[d.part=='repo']),('실제 자료 넷',d[d.world.isin(real)]),*[(k,d[d.world==k]) for k in ('same','traits','face')]):
        print('##',n); print(q.groupby(['device','method','world'],sort=False)[T+['writes']].mean().groupby(['device','method'],sort=False).mean().round(1).to_string()); x=q.groupby(['device','seed','method'])[T].mean().unstack('method')
        for v in DEVS: print('  ',v,'circuit-Q3',{c:ci(x.loc[v][c]['circuit']-x.loc[v][c]['Q3']) for c in T},'| circuit-formula',{c:ci(x.loc[v][c]['circuit']-x.loc[v][c]['formula']) for c in T},flush=True)
if __name__=='__main__':
    warnings.filterwarnings('ignore'); N=int(ARG[1]) if len(ARG)>1 else 12; rows=[]; J=[('made',k,9800+i) for i in range(N) for k in ('same','traits','face')]+[('repo',w,1500000+i) for i in range(N) for w in circ.WORLD]
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for i,r in enumerate(ex.map(f,J)):
            rows+=r
            if i%12==11 or i==len(J)-1: d=pd.DataFrame(rows,columns=['part','world','seed','device','method',*C,'writes']); d.round(3).to_csv(ARG[0],index=False)
    report(d)
