import sys;sys.path.insert(0,'/tmp')
from s9 import *
random.seed(31);C=random.choice
def one2(x):
    v=[]
    for s in(1,2,3):
        w=[(A,go(x,A,s)) for A in(8,4,6,2)];v+=w
        if min(z['r'] for _,z in w)<(66 if s==1 else 60):break
    return x,v
L=[f"NEWR 1 ES {C([.3,.35,.4,.45])} VT {C([2,4,6,9])} GI {C([.5,1,2])} GE {C([3,4,6,8])} TF {C([80,150,400,1000])} FA {C([.15,.26,.4,.6])} ETA {C([.04,.06,.1,.15])} DP {C([.03,.06,.1,.15])} NOI {C([.02,.08])} EP {C([.3,.5,.7])}" for _ in range(230)]
with ThreadPoolExecutor(2) as e:
    for q in as_completed([e.submit(one2,x) for x in L]):
        x,v=q.result();n=len(v)//4;m=[round(sum(z['r'] for A,z in v if A==a)/n) for a in(2,4,6,8)];sl=[round(sum(z.get('sil',0) for A,z in v if A==a)/n) for a in(2,4,6,8)];ra=[round(sum(z.get('rat',0) for A,z in v if A==a)/n,2) for a in(2,4,6,8)];print(n,min(m),m,'sil',sl,'rat',ra,'|',x,flush=True)
