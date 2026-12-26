import subprocess,random,sys,statistics as S
from concurrent.futures import ThreadPoolExecutor
A="WD 6 PRE 1 DP .8 GL .2 NE 1000 FL 1 W0 .02 KS 30 WS .8 HM 3 LO -5 HR .02 TGT .0005 "
def go(j):
    a,s=j;o=subprocess.run(['/tmp/r6',str(s)]+(A+a).split(),capture_output=True,text=True);d={}
    for l in o.stdout.splitlines():
        p=l.split(',')
        if p[1] in('all','free_off') and p[3]=='seen':d['on' if p[1]=='all' else 'off']=float(p[4])*100
    e=o.stderr.strip().split('\n')
    if len(e)>1 and e[-2][:1]=='P':
        q=e[-2].split(',');z=e[-1].split(',');d.update(pur=float(q[1])*100,right=float(q[4])*100,oth=float(q[5])*100,act=float(z[0]),pair=float(z[1]),cov=float(z[2]))
    return d
def run(L,seeds):
    J=[(a,s) for a in L for s in seeds]
    with ThreadPoolExecutor(2) as e:R=dict(zip(J,e.map(go,J)))
    for a in L:
        x=[R[a,s] for s in seeds];print(f"{a:60s}",' '.join(f"{k} {S.mean(q.get(k,0) for q in x):.0f}" for k in('on','off','act','pair','cov','pur','right','oth')),flush=True)
