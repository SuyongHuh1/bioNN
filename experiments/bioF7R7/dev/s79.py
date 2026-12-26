import sys;sys.path.insert(0,'/tmp')
from s7 import *
b="NEWR 1 DP 0.02 GI 2.2 ETA 0.06 NOI 0.08 HR 0.05 HP .00125 "
L=[b+f"HX 9 HPR {h} EP {e}" for h in(.0035,.005,.007,.01) for e in(0,.5,.9)]+[b+f"HX {x} EP {e}" for x in(-.3,0,.2,.4,.7) for e in(0,.9)]
def f(j):
    x,A,s=j;k=2;o=subprocess.run(['/tmp/r7',str(s)]+(B+f"NA {A} NB 2 SZ {24*k} NE {(A+4)*24*k} SC {1/k} "+x).split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'})
    q=o.stdout.splitlines()[-1].split(',')
    if q[2]=='99999':return "dead"
    e={l.split()[0]:l.split()[1:] for l in o.stderr.splitlines()};return f"{100*float(q[4]):.0f}/{100*float(q[5]):.0f}({100*float(e['LIN'][2]):.0f} {e['LIN'][3]})"
J=[(x,A,s) for x in L for A in(2,4,6,8) for s in(1,2)]
with ThreadPoolExecutor(2) as e:R=dict(zip(J,e.map(f,J)))
print('right/silent(learned-sum ratio)')
for x in L:print(x[len(b):],' | '.join(' '.join(R[x,A,s] for s in(1,2)) for A in(2,4,6,8)))
