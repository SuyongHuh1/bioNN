import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *; import join_confirm as c1
J2=dict(TAIL,own=2,readb=1,gate=.2,D=32); S={'Vec 8':CIRC,'Join 2':J2,'Vec 8, 32 g.2':dict(CIRC,D=32,gate=.2),'Join 2, no chance':dict(J2,pool=1,flush=0)}; D3=DEV[1:]; RH=(0,.2)
def q3(j):
    w,s=j; big=w in ('same','traits','face'); o={}
    if big: W=lm.make(w,s); sc=lambda P: lm.score(W,P)
    else:
        v=WORLD[w]; W=lm.qw.real(s,**v) if 'name' in v else lm.qw.world(s,**v); K=circ.cats(W); ex=[(a,g,W['Z'][a,g]) for a,g,k in W['Q'] if k=='예외']
        def sc(P): r=[100*(P==W['Z'])[k].mean() if k.any() else np.nan for k in K]; r[2]=100*np.mean([P[a,g]==y for a,g,y in ex]) if ex else np.nan; return r
    for d in D3: o[d+'|Q3']=list(sc(dm.q3dev(W,d)))+[np.nan]
    return w,s,o
if __name__=='__main__':
    E=pool(exam,[(8800+i,D3,S,RH) for i in range(40)]); X=pool(c1.qexam,range(8800,8840)); E=[{**a,**b} for a,b in zip(E,X)]; print('-- exception or change'); showexam(E,D3,['Q3','Q3 fixed',*S],RH)
    both=lambda d,n,rho: np.array([np.mean([np.array(w[f'{d}|{n}|{a_}/{b_}|{rho}|changed'])*np.array(w[f'{d}|{n}|{a_}/{b_}|{rho}|exception']) for a_,b_ in CE3]) for w in E])*100
    for rho in RH:
        for d in D3: print(f'   {rho} {d}: Join 2 minus Q3 fixed',ci(both(d,'Join 2',rho)-both(d,'Q3 fixed',rho)),'| minus Vec 8',ci(both(d,'Join 2',rho)-both(d,'Vec 8',rho)),'| minus Vec 8 32 g.2',ci(both(d,'Join 2',rho)-both(d,'Vec 8, 32 g.2',rho)),flush=True)
    L=[(w,1510000+i) for w in WORLD for i in range(24)]+[(k,9820+i) for k in ('same','traits','face') for i in range(16)]
    R=pool(life2,[(w,s,D3,S) for w,s in L]); Y=pool(q3,L); R=[(w,s,{**o,**p}) for (w,s,o),(_,_,p) in zip(R,Y)]; print('-- eight worlds || made: unlived, exception, unheard'); M=show2(R,D3,['Q3',*S],'Vec 8'); T=lambda d,n: np.nanmean(small(M,d+'|'+n)[:,:,:5],2).mean(0)
    for d in D3:
        for b in ('Q3','Vec 8','Vec 8, 32 g.2'):
            z=small(M,d+'|Join 2')-small(M,d+'|'+b); print('  ',d,'Join 2 minus',b,'| all',ci(T(d,'Join 2')-T(d,b)),'|',' '.join(f'{k} {ci(np.nanmean(z[:,:,i],0))}' for i,k in enumerate(KIND)),'| made unlived:',' '.join(f'{k} {ci(np.array(M[d+"|Join 2"][k])[:,1]-np.array(M[d+"|"+b][k])[:,1])}' for k in ('same','traits','face')),flush=True)
        print('  ',d,'no chance minus Join 2 | all',ci(T(d,'Join 2, no chance')-T(d,'Join 2')),flush=True)
