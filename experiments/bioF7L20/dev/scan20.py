import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import statistics as S
base=open('/tmp/base').read().strip()
def f(a):
    t,m,s=a;o=subprocess.run(f"/tmp/run20 {s} {base} {t} {m}",shell=True,capture_output=True,text=True).stdout;d={}
    for l in o.splitlines():
        p=l.split(',')
        if p[:2]==['R','all']:d['steps']=float(p[3])
        if p[0]=='D':d['spread']=float(p[1])
        if p[0]=='C':d.update(zip('own other in uniq share w l l02 gate'.split(),map(float,p[1:])))
    return d
def run(tasks,arms,seeds):
    J=[(t,m,s) for t in tasks for m in arms for s in seeds]
    with ThreadPoolExecutor(2) as e:R=list(e.map(f,J))
    for t in tasks:
        print('##',t)
        for m in arms:
            x=[r for j,r in zip(J,R) if j[0]==t and j[1]==m]
            print(f"{m:46s}",' '.join(f"{k} {S.mean(r[k] for r in x):.4g}" for k in x[0]),flush=True)
