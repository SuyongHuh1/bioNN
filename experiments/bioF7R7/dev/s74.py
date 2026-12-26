import sys;sys.path.insert(0,'/tmp')
from s7 import *
X={"fix(old rule)":"DP .007 GI .8 ETA .173 NOI .02 HR .03 HP .005 HX 9","new a":"NEWR 1 DP 0.04 GI 1.156 ETA 0.06 NOI 0.02 HR 0.1 HP 0.005 HX 0.8","new b":"NEWR 1 DP 0.02 GI 2.2 ETA 0.06 NOI 0.08 HR 0.05 HP 0.0035 HX 9"}
def f(j):
    n,A,s=j;k=2;o=subprocess.run(['/tmp/r7d',str(s)]+(B+f"NA {A} NB 2 SZ {24*k} NE {(A+4)*24*k} SC {1/k} "+X[n]).split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'})
    q=o.stdout.splitlines()[-1].split(',');e={l.split()[0]:l.split()[1:] for l in o.stderr.splitlines()}
    return f"{n:14s} A{A} s{s} right {float(q[4]):.2f} silent {float(q[5]):.2f} | decode-outcome {e['IN'][0]} decode-A {e['IN'][1]} A-per-cell {e['IN'][2]} bias {e['IN'][3]} act {e['IN'][4]} n {e['IN'][5]} | to-right/wrong from A {e['DG'][4]} {e['DG'][5]} B {e['DG'][6]} {e['DG'][7]} res {e['DG'][8]} {e['DG'][9]}"
with ThreadPoolExecutor(2) as e:
    for l in e.map(f,[(n,A,s) for n in X for A in(2,4,6,8) for s in(1,2)]):print(l,flush=True)
