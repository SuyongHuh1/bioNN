import sys;sys.path.insert(0,'/tmp')
from s7 import *
R={"old":"DP .007 GI .8 ETA .173 NOI .02 HR .03 HX 9","new":"NEWR 1 DP 0.02 GI 2.2 ETA 0.06 NOI 0.08 HR 0.05 HX 9"}
def f(j):
    n,h,hr,A,s=j;k=2;o=subprocess.run(['/tmp/r7',str(s)]+(B+f"NA {A} NB 2 SZ {24*k} NE {(A+4)*24*k} SC {1/k} {R[n]} HP {h} "+(f"HPR {hr}" if hr else "")).split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'})
    q=o.stdout.splitlines()[-1].split(',')
    if q[2]=='99999':return j,"dead"
    e={l.split()[0]:l.split()[1:] for l in o.stderr.splitlines()};L=e['LIN'];return j,f"right {float(q[4]):.2f} silent {float(q[5]):.2f} ideal {L[0]} {L[1]} learned {L[2]} {L[3]} act {e['IN'][4]} A/cell {e['IN'][2]}"
J=[(n,h,hr,A,1) for n in R for h in(.0006,.00125,.0025,.0035) for hr in(0,.005,.015) for A in(4,8)]
with ThreadPoolExecutor(2) as e:
    for j,l in e.map(f,J):print(j,l,flush=True)
