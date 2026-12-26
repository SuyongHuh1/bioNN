import sys,random;sys.path.insert(0,'/tmp');from s63 import *
random.seed(12);c=cell(8,2,4);C=random.choice
L={f"{c} HX {C([.5,.8,1.1,1.5])} HP {C([.002,.0025,.003,.0035,.004])} DP {C([.003,.007,.015,.03])} GI {C([.8,1.156,1.6,2.2])} ETA {C([.06,.1,.173])} HR {C([.05,.1])} NOI {C([.02,.08])}" for _ in range(75)}
from concurrent.futures import as_completed
def one(x):
    v=[go((x,1))]
    if v[0][0]>=65:v.append(go((x,2)))
    return x,v
with ThreadPoolExecutor(2) as e:
    for q in as_completed([e.submit(one,x) for x in sorted(L)]):
        x,v=q.result();print(round(sum(a[0] for a in v)/len(v)),len(v),[tuple(round(float(b)) for b in a) for a in v],x[len(c):],flush=True)
