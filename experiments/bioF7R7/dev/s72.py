import sys,time;sys.path.insert(0,'/tmp')
import s7;from s7 import *
c="DP .007 GI .8 ETA .173 NOI .02 HR .03 HX 9 ";V={"fix":"","self.5":"AL .5 TR 60000","self.8":"AL .8 TR 60000"}
J=[(f"{n} HP{h}",c+f"HP {h} "+x,A,s) for h in(.0025,.01) for n,x in V.items() for A in(2,4,8) for s in(1,2)]+[("fix dp.058",c+"HP .005 DP .058",A,s) for A in(2,4,8) for s in(1,2)]+[("fix HP.005",c+"HP .005",A,s) for A in(6,12) for s in(1,2)]
def f(j):
    t=time.time();r=go(j[1],j[2],j[3]);return j[0],j[2],r,round(time.time()-t)
with ThreadPoolExecutor(2) as e:
    D={}
    for n,A,r,t in e.map(f,J):D.setdefault((n,A),[]).append((r,t))
for k,v in D.items():print(k,v,flush=True)
