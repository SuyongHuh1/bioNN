import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *
JO=dict(race=1,margin=1.5,own=2,D=24); SETS={'Q3-Vec':{},'Q3-Join':JO,'Q3-Join 48':dict(JO,D=48),'Join, no chance write':dict(JO,pool=1,flush=0)}; D3=DEV[1:]; RH=(0,.2); QS={'Q3':(.4,1.),'Q3 fixed':(.12,.5)}
def real_(d): return dict(form=1,even=2,whole=1,**dm.real(d))
def qlife(j):
    w,s=j; use_fixed(); v=WORLD[w]; W=world_.real(s,**v) if 'name' in v else world_.world(s,**v); o={}
    for d in D3:
        for n,(tk,fd) in QS.items(): LX.tune(tk,fd); m=world_.live(W,fair=1,rest=20,**real_(d)); Z=pulses(W,m)[:,:,0]; ok=(Z.argmax(1)==W['y'])&(Z.max(1)>0); o[d+'|'+n]=[100*ok[W['c']==q].mean() if (W['c']==q).any() else np.nan for q in KIND]+[0]
    return w,s,o
def qexam(s):
    use_fixed(); r,kind,base,Q=world(s); o={}
    for d in D3:
        for n,(tk,fd) in QS.items():
            for a_,b_ in CE3:
                for rho in RH:
                    for sc in SC:
                        LX.tune(tk,fd); put5(fair=1); m=Mem(A,G,s,**real_(d)); m.live(base,8); m.live([],12)
                        for ep in story(np.random.default_rng([s,a_,b_,int(100*rho)]),Q,sc,a_,b_,rho): m.live(ep,1); m.live([],4)
                        Z=pulses(dict(Q=[(q['q'],q['g'],'') for q in Q],s=s),m)[:,:,0]; o[f'{d}|{n}|{a_}/{b_}|{rho}|{sc}']=[int((y.argmax() if y.max()>0 else -1)==((q['v']+q['d'])%V if sc=='changed' else q['v'])) for y,q in zip(Z,Q)]
    return o
def made(j):
    k,s=j; W=lm.make(k,s); o={}
    for d in D3:
        for n in ('Q3-Vec','Q3-Join'): m=Join(W['A'],W['G'],s+1,d,**SETS[n]); m.live(W['e1'],8).live([],20).live(W['e2'],2).live([],4); o[d+'|'+n]=lm.score(W,m.out())
    return k,o
if __name__=='__main__':
    E=pool(exam,[(8700+i,D3,SETS,RH) for i in range(40)]); X=pool(qexam,range(8700,8740)); E=[{**a,**b} for a,b in zip(E,X)]; N=[*QS,*SETS]; print('-- exception or change'); showexam(E,D3,N,RH)
    both=lambda d,n,rho: np.array([np.mean([np.array(w[f'{d}|{n}|{a_}/{b_}|{rho}|changed'])*np.array(w[f'{d}|{n}|{a_}/{b_}|{rho}|exception']) for a_,b_ in CE3]) for w in E])*100; ci=lambda z: f'{z.mean():+.1f} ± {1.96*z.std(ddof=1)/len(z)**.5:.1f}'
    for rho in RH:
        for d in D3: print(f'   {rho} {d}: Join minus Q3 fixed',ci(both(d,'Q3-Join',rho)-both(d,'Q3 fixed',rho)),'| minus Vec',ci(both(d,'Q3-Join',rho)-both(d,'Q3-Vec',rho)),flush=True)
    R=pool(life,[(w,1500000+i,D3,SETS) for w in WORLD for i in range(40)]); print('-- eight worlds'); M=showlife(R,D3,SETS,'Q3-Vec'); a=lambda d,n: np.nanmean(M[d+'|'+n][:,:,:5],2).mean(0)
    for d in D3:
        print('  ',d,'no chance write minus Join',ci(a(d,'Join, no chance write')-a(d,'Q3-Join')),'| Join minus Vec by kind',' '.join(f'{k} {ci(np.nanmean(M[d+"|Q3-Join"][:,:,i]-M[d+"|Q3-Vec"][:,:,i],0))}' for i,k in enumerate(KIND)),flush=True)
    T=pool(made,[(k,9800+i) for k in ('same','traits','face') for i in range(16)]); print('-- made worlds: lived, unlived, exception, heard, unheard')
    for k in ('same','traits','face'):
        for d in D3: v,j=[np.array([o[d+'|'+n] for q,o in T if q==k]) for n in ('Q3-Vec','Q3-Join')]; print('  ',k,d,'Vec',v.mean(0).round(1),'Join',j.mean(0).round(1),'unlived',ci(j[:,1]-v[:,1]),flush=True)
    Y=pool(qlife,[(w,1500000+i) for w in WORLD for i in range(16)]); print('-- eight worlds, Q3 (first 16 seeds)'); K=showlife(Y,D3,QS,'Q3')
    for d in D3: print('  ',d,'Join minus Q3 fixed, same 16 seeds',ci(a(d,'Q3-Join')[:16]-np.nanmean(K[d+'|Q3 fixed'][:,:,:5],2).mean(0)),flush=True)
