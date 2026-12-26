import sys;sys.path.insert(0,'/tmp')
from s7 import *
random.seed(21);C=random.choice;L=[]
for i in range(70):L.append(f"NEWR 1 DP {C([.01,.02,.04,.08,.12])} GI {C([.8,1.156,1.6,2.2])} ETA {C([.06,.1,.173])} NOI {C([.02,.08])} HR {C([.03,.05,.1])} HP {C([.0025,.0035,.005,.007])} HX {C([.8,9])}")
def job(x):
    v=[]
    for A,s in((4,1),(6,1),(8,1),(2,1),(6,2),(4,2)):
        v.append((A,)+go(x,A,s,2))
        if v[-1][1]<65:break
    return x,v
with ThreadPoolExecutor(2) as e:
    for q in as_completed([e.submit(job,x) for x in L]):
        x,v=q.result();print(len(v),min(a[1] for a in v),v,x,flush=True)
