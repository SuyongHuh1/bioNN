import sys;sys.path.insert(0,'/tmp')
from s7 import *
random.seed(5);C=random.choice;L=[]
for i in range(56):
    c=f"DP {C([.003,.007,.015,.03])} GI {C([.5,.8,1.2,2.2])} ETA {C([.173,.25,.35])} NOI {C([.02,.04])} HR {C([.03,.05,.1])} HP {C([.004,.005,.006])} HX 9"
    L+=[c,c+f" AL {C([.5,.7,.9])} TR {C([20000,60000])}"]
def job(x):
    v=[]
    for s in(1,2,3):
        w=[go(x,A,s) for A in(2,4,8)];v+=w
        if min(a[0] for a in w)<62:break
    return x,v
with ThreadPoolExecutor(2) as e:
    for q in as_completed([e.submit(job,x) for x in L]):
        x,v=q.result();n=len(v);p=[round(sum(v[i][0] for i in range(a,n,3))/(n//3)) for a in(0,1,2)];sl=[round(sum(v[i][1] for i in range(a,n,3))/(n//3)) for a in(0,1,2)];print(n,min(p),p,'sil',sl,x,flush=True)
