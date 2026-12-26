import subprocess,os,statistics as S
from concurrent.futures import ThreadPoolExecutor
BEST="TH 1.327 W0 0.03405 GI 1.156 ETA 0.173 TX 3.333 FA 0.2625 TF 37.23 HP 0.005106 HR 0.1 TA 3.423 TB 6.256 PC 0.7865 NOI 0.02 DP 0.0583 GL 0.01652 TS 55.93 DM 9.981"
def go(j):
    x,s=j;p=subprocess.run(['/tmp/sp',str(s),'WD','3']+(BEST+' '+x).split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'});o=p.stdout.splitlines()[-1].split(',')
    d=[l for l in p.stderr.splitlines() if l[:3]=='SEL'];dead=o[2]=='99999';return 50 if dead else 100*float(o[4]),dead,100*float(d[0].split()[2]) if d else 0,100*float(o[5])
def run(L,seeds):
    J=[(x,s) for x in L for s in seeds]
    with ThreadPoolExecutor(2) as e:R=dict(zip(J,e.map(go,J)))
    for x in L:
        v=[R[x,s] for s in seeds];print(f"{x:52s} right {S.mean(q[0] for q in v):.0f} dead {sum(q[1] for q in v)} split {S.mean(q[2] for q in v):.0f} silent {S.mean(q[3] for q in v):.0f}",flush=True)
def cell(a,b,k,f=0):return f"NA {a} NB {b} SZ {24*k} NE {(a+b+2)*24*k+f} SC {1/k:.5g}"
