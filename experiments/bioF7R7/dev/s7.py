import sys,random,subprocess,os
from concurrent.futures import ThreadPoolExecutor,as_completed
B="WD 3 TH 1.327 W0 0.03405 TX 3.333 FA 0.2625 TF 37.23 TA 3.423 TB 6.256 PC 0.7865 DM 9.981 GL 0.01652 TS 55.93 "
def go(x,A,s,k=4,exe='/tmp/r7'):
    o=subprocess.run([exe,str(s)]+(B+f"NA {A} NB 2 SZ {24*k} NE {(A+4)*24*k} SC {1/k} "+x).split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'})
    q=o.stdout.splitlines()[-1].split(',');d=[l for l in o.stderr.splitlines() if l[:3]=='SEL'];return 50 if q[2]=='99999' else round(100*float(q[4])),round(100*float(q[5])),round(100*float(d[0].split()[2])) if d else -1
def one(x):
    v=[]
    for A in(2,4,8):
        v.append(go(x,A,1))
        if v[-1][0]<62:break
    if len(v)==3:v+=[go(x,A,2) for A in(2,4,8)]
    return x,v
if __name__=='__main__':
    random.seed(int(sys.argv[1]));N=int(sys.argv[2]);C=random.choice;L=[]
    for i in range(N):
        c=f"DP {C([.007,.015,.03,.058])} GI {C([.8,1.156,1.6,2.2])} ETA {C([.06,.1,.173])} NOI {C([.02,.08])} "
        L.append([c+f"HR {C([.05,.1])} HP {C([.0025,.0035,.005,.007])} HX {C([.8,1.5,9])}",
          c+f"HR {C([.05,.1])} HP {C([.0025,.0035,.005])} HX {C([.8,1.5,9])} AL {C([.3,.5,.7,.9])} TR {C([5000,20000])}",
          c+f"HR 0 PK {C([.5,.6,.7,.8,.9])} TP {C([3000,10000,40000])} LO {C([.2,.6])}"][i%3])
    with ThreadPoolExecutor(2) as e:
        for q in as_completed([e.submit(one,x) for x in L]):
            x,v=q.result();n=len(v);m=min(a[0] for a in v) if n==6 else 0;print(m,n,v,x,flush=True)
