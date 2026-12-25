import subprocess,random,sys,statistics as S,itertools
from concurrent.futures import ThreadPoolExecutor
def go(j):
    a,w,s=j;o=subprocess.run(['/tmp/rf',str(s)]+w.split()+a.split(),capture_output=True,text=True).stdout.splitlines()
    d={}
    for l in o:
        p=l.split(',')
        if p[1]=='all' and p[2]!='0':d[p[3]]=float(p[4])*100;d['dead']=float(p[2]=='99999')*100
        if p[1]=='all' and p[3]=='fork':d['links']=float(p[6])/1000
    return d
def run(A,W,seeds,show=None,key=None):
    J=[(a,w,s) for a in A for w in W for s in seeds]
    with ThreadPoolExecutor(2) as e:R=dict(zip(J,e.map(go,J)))
    out=[]
    for a in A:
        r=[]
        for w in W:
            x=[R[a,w,s] for s in seeds];r.append({k:S.mean(q.get(k,0) for q in x) for k in x[0]})
        out.append((a,r))
    if key:out.sort(key=lambda t:-key(t[1]))
    for a,r in out[:show]:print(f"{a:52s}",' | '.join(' '.join(f"{k} {v:.0f}" for k,v in q.items()) for q in r),flush=True)
