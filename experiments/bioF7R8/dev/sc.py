import subprocess,sys,os,statistics as st
from concurrent.futures import ThreadPoolExecutor as T
from collections import defaultdict
Q="WD 3 TH 1.327 W0 0.03405 GI 1.156 ETA 0.173 TX 3.333 FA 0.2625 TF 37.23 HP 0.005106 HR 0.1 TA 3.423 TB 6.256 PC 0.7865 NOI 0.02 DP 0.0583 GL 0.01652 TS 55.93 DM 9.981 "
CAP="HX .8 HP .0025 DP .015 GI .8 ETA .1 HR .05 NOI .08 "
G=[l.strip() for l in sys.stdin if l.strip()];S=range(1,1+int(sys.argv[1]));AS=[int(x) for x in sys.argv[2].split(',')];K=4
def go(j):
    x,A,s=j;o=subprocess.run(['./s',str(s)]+(Q+f"NA {A} NB 2 SZ {24*K} NE {(A+4)*24*K} SC {1/K} "+x.replace('cap',CAP)).split(),capture_output=True,text=True).stdout.splitlines()[-1].split(',')
    return x,A,(50 if o[2]=='99999' else 100*float(o[4]),100*float(o[5]),o[2]=='99999')
D=defaultdict(list)
for x,A,v in T(2).map(go,[(x,A,s) for x in G for A in AS for s in S]):
    D[x,A].append(v)
    if A==AS[-1] and len(D[x,A])==len(S):print(f'[{x}]',' | '.join(f"A{a} "+' '.join(f'{v[0]:.0f}/{v[1]:.0f}'+'X'*v[2] for v in D[x,a]) for a in AS),flush=True)
