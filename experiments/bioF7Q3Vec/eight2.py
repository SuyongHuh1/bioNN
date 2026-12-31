import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import newsmix as nm, lifemix as lm, numpy as np
from speak import WORLD
KIND=('겪음','안 겪음','예외','소식, 들음','소식, 못 들음')
def f(job):
    n,s,cfg=job; v=WORLD[n]; W=lm.qw.real(s,**v) if 'name' in v else lm.qw.world(s,**v); ag=np.array([(a,g) for a,g,_ in W['Q']])
    sc=lambda P:[100*(P[ag[:,0],ag[:,1]]==W['y'])[W['c']==k].mean() if (W['c']==k).any() else np.nan for k in KIND]
    o={'Q3 pulse':sc(lm.q3p(W)),'search':sc(lm.search_(W))}
    for m,c in cfg.items(): o[m]=sc(nm.run(W,**c).out())
    return n,s,o
