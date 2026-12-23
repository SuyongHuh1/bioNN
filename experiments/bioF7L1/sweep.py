
import subprocess,pathlib,time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd,numpy as np
def sweep(X,exe,arms,seeds,out):
    out=pathlib.Path(out);out.mkdir(exist_ok=True)
    def f(j):
        nm,k,s=j;p=out/f'{nm}__{s}.csv'
        if p.exists() and p.stat().st_size:return
        o=subprocess.run(f'ulimit -s 65536; {X}/{exe} {s} '+' '.join(f'{a} {b}' for a,b in k.items()),shell=True,capture_output=True,text=True)
        assert o.returncode==0,(nm,s,o.stderr);p.write_text(o.stdout)
    with ThreadPoolExecutor(2) as e:list(e.map(f,[(n,k,s) for s in seeds for n,k in arms.items()]))
def load(out,arms):
    L=[];H=[]
    for nm in arms:
        for p in sorted(pathlib.Path(out).glob(nm+'__*.csv')):
            for l in open(p):
                q=l.strip().split(',')
                if q[0]=='L':L.append([nm]+list(map(float,q[1:])))
                elif q[0]=='H':H.append([nm]+list(map(float,q[1:])))
    L=pd.DataFrame(L,columns='arm seed type rev lim A B W err cure gain loss empty dead rej nvalid'.split());pc=lambda s:s.astype(int).map(lambda x:bin(x).count('1'))
    L['J']=(pc(L.A)+pc(L.B))/8*100;L['full']=((L.A==15)&(L.B==15))*100.
    return L,pd.DataFrame(H,columns='arm seed type rev lim row dist mass n tow away none fix'.split())
def tab(L,arms,lim=4096):
    return L[L.lim==lim].groupby('arm')[['J','full','W','err','cure','gain','loss','empty','rej']].mean().reindex(list(arms)).round(1)
