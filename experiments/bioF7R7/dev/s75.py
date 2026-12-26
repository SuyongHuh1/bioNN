import sys;sys.path.insert(0,'/tmp')
from s7 import *
random.seed(8);C=random.choice;L=[]
for i in range(110):L.append(f"NEWR {i%2} EP {C([.5,.8,1])} DP {C([.003,.01,.02,.04,.08])} GI {C([.8,1.156,1.6,2.2])} ETA {C([.06,.1,.173,.3])} NOI {C([.02,.08])} HR {C([.03,.05,.1])} HP {C([.0025,.0035,.005,.007])} HX {C([.8,9])}")
def job(x):
    v=[]
    for A,s in((4,1),(6,1),(8,1),(2,1),(6,2),(4,2)):
        v.append((A,)+go(x,A,s,2))
        if v[-1][1]<70:break
    return x,v
with ThreadPoolExecutor(2) as e:
    for q in as_completed([e.submit(job,x) for x in L]):
        x,v=q.result();print(len(v),min(a[1] for a in v),v,x,flush=True)
