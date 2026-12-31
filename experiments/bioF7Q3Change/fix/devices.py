"""Conditions 5 on real devices: Q3 as it was, Q3 fixed, and Q3-Vec in the form that was preregistered as 7 (spill), in the same worlds and stories.  Q3's own contacts live on the device; Q3-Vec keeps its direct memory in a formula."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); from fixed import *
import os; sys.path.insert(0,os.environ.setdefault('BIONN',str(Path(__file__).resolve().parents[3]))+'/experiments/bioF7Q3Vec')
import devmix as dm, devcheck as dc
DEV=dc.DEVS; CE=((1,1),(2,2),(4,3)); RH=(0,.2)
def job(s):
    use_fixed(); r,kind,base,Q=world(s); o={}
    W=dict(A=A,G=G,s=s,ch=[]); V0={}
    for d in DEV: m=dm.Dev(W,s+1,dv=dm.real(d),**dc.SPILL); m.live(base,8); m.live([],12); V0[d]=m
    for k,n in CE:
        for rho in RH:
            for sc in SC:
                D_=story(np.random.default_rng([s,k,n,int(100*rho)]),Q,sc,k,n,rho); goal=lambda q: (q['v']+q['d'])%V if sc=='changed' else q['v']
                for d in DEV:
                    m=copy.deepcopy(V0[d])
                    for ep in D_: m.live(ep,1); m.live([],4)
                    P_=m.out(); o[f'{k}/{n}|{rho}|{sc}|{d}|Q3-Vec']=[int(P_[q['q'],q['g']]==goal(q)) for q in Q]
                    kw={} if d=='ideal' else dict(form=1,even=2,whole=1,**dm.real(d))
                    for name,(tk,fd) in (('Q3',(.4,1.)),('Q3 fixed',(.12,.5))):
                        LX.tune(tk,fd); put5(fair=1); m=Mem(A,G,s,**kw); m.live(base,8); m.live([],12)
                        for ep in D_: m.live(ep,1); m.live([],4)
                        Z=pulses(dict(Q=[(q['q'],q['g'],'') for q in Q],s=s),m)[:,:,0]; o[f'{k}/{n}|{rho}|{sc}|{d}|{name}']=[int((y.argmax() if y.max()>0 else -1)==goal(q)) for y,q in zip(Z,Q)]
    return o
if __name__=='__main__':
    S=int(sys.argv[1])
    with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(job,range(8500,8500+S)))
    (F_/'devices.json').write_text(json.dumps(R))
    for rho in RH:
        print('== companions differ with chance',rho)
        for d in DEV:
            for x in ('Q3','Q3 fixed','Q3-Vec'):
                g=lambda sc: np.array([[w[f'{k}/{n}|{rho}|{sc}|{d}|{x}'] for k,n in CE] for w in R],float); c,e,q=g('changed'),g('exception'),g('quiet'); b=c*e; w=b.mean((1,2)); print(f'  {d:14s} {x:9s} both {100*b.mean():5.1f} ± {196*w.std(ddof=1)/S**.5:4.1f} | changed {100*c.mean():5.1f} exception {100*e.mean():5.1f} quiet {100*q.mean():5.1f} | '+' '.join(f'{k}/{n}:{100*b[:,i].mean():.0f}' for i,(k,n) in enumerate(CE)))
