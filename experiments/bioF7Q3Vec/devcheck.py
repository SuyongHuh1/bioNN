import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import devmix as dm, lifemix as lm, numpy as np
from speak import WORLD
KIND=('겪음','안 겪음','예외','소식, 들음','소식, 못 들음'); CFG=dict(U=2.,R=1.5,pool=1.,gate=.3,hold=0.,hum=.3); SPILL=dict(U=2.,R=1.5,pool=2.,gate=.3,hold=0.,hum=.3,flush=.3); DEVS=('ideal','FeFET (HZO)','AlOx/HfO2','EpiRAM (SiGe)')
def f(job):
    part,n,s,*q=job; cfg=q[0] if q else CFG
    if part=='made': W=lm.make(n,s); sc=lambda P:lm.score(W,P)
    else:
        v=WORLD[n]; W=lm.qw.real(s,**v) if 'name' in v else lm.qw.world(s,**v); ag=np.array([(a,g) for a,g,_ in W['Q']]); sc=lambda P:[100*(P[ag[:,0],ag[:,1]]==W['y'])[W['c']==k].mean() if (W['c']==k).any() else np.nan for k in KIND]
    o=[]
    for d in DEVS:
        o.append([part,n,s,d,'Q3',*sc(dm.q3dev(W,d)),np.nan]); m=dm.run(W,d,**cfg); o.append([part,n,s,d,'new',*sc(m.out()),m.nw/(m.u.size+2*m.W.size)])
    return o
