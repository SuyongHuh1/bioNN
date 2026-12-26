import random,sys,subprocess
from concurrent.futures import ThreadPoolExecutor as T,as_completed
exec(open('sc.py').read().split("G=[")[0]);K=4
random.seed(int(sys.argv[1]));C=random.choice
def go(x,A,s):
    o=subprocess.run(['./s',str(s)]+(Q+f"NA {A} NB 2 SZ {24*K} NE {(A+4)*24*K} SC {1/K} "+x).split(),capture_output=True,text=True).stdout.splitlines()[-1].split(',')
    return (50 if o[2]=='99999' else 100*float(o[4]),100*float(o[5]))
def one(x):
    v=[]
    for s in (1,2):
        for A in (4,8,2):
            v.append(go(x,A,s))
            if v[-1][0]<60:return x,v
    return x,v
X=[f"NEWR 1 HX {C([.5,1.5,3,9])} HP {C([.0015,.0025,.005,.01])} DP {C([.01,.02,.04,.08])} GI {C([.8,1.156,1.6,2.4])} ETA {C([.06,.1,.173])} HR {C([.03,.05,.1])} NOI {C([.02,.08])} GL {C([.004,.0165,.05])} FA {C([.26,.6])} TH {C([1.327,2])}" for _ in range(int(sys.argv[2]))]
with T(2) as e:
    for q in as_completed([e.submit(one,x) for x in X]):
        x,v=q.result()
        if len(v)>=3:print(len(v),' '.join(f'{a:.0f}/{b:.0f}' for a,b in v),x,flush=True)
