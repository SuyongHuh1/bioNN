import random,sys,time,json,os
from concurrent.futures import ThreadPoolExecutor as T
src=open('rs.py').read().split("def one")[0].replace("random.seed(int(sys.argv[1]))","random.seed(int(sys.argv[1]))");exec(src.replace("import random,sys,subprocess","import subprocess"))
R=dict(NEWR=1,HX=9,HP=.005,DP=.02,GI=1.156,ETA=.1,HR=.1,NOI=.08,GL=.05,FA=.26,TH=2,TX=3.333,TF=37,W0=.034,PC=.79,TS=56,TA=3.4,TB=6.3)
if os.path.exists('best.json'):R,B=json.load(open('best.json'))
else:B=None
t0=time.time();e=T(2)
def ev(r):
    x=' '.join(f'{k} {v:.4g}' for k,v in r.items());v=list(e.map(lambda j:go(x,*j),[(A,s) for A in (8,4,2) for s in (1,2,3)]));m=[sum(q[0] for q in v[i:i+3])/3 for i in (0,3,6)];return sum(m)/3+.5*min(m),m,[sum(q[1] for q in v[i:i+3])/3 for i in (0,3,6)]
if B is None:B=ev(R);print(B,flush=True)
while time.time()-t0<555:
    r=dict(R)
    for k in random.sample([k for k in R if k!='NEWR'],3):r[k]=r[k]*random.choice([.6,.8,1.25,1.6])
    r['PC']=min(1,r['PC']);b=ev(r)
    if b[0]>B[0]:R,B=r,b;json.dump([R,B],open('best.json','w'));print(f'{B[0]:.1f}',*(f'{x:.0f}/{y:.0f}' for x,y in zip(B[1],B[2])),{k:round(v,4) for k,v in R.items()},flush=True)
