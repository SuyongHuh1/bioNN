import sys;sys.path.insert(0,'/tmp')
from s7 import *
X={"old":"DP .007 GI .8 ETA .173 NOI .02 HR .03 HP .005 HX 9","new b":"NEWR 1 DP 0.02 GI 2.2 ETA 0.06 NOI 0.08 HR 0.05 HP 0.0035 HX 9","EP":"NEWR 0 EP 0.8 DP 0.04 GI 1.6 ETA 0.173 NOI 0.02 HR 0.03 HP 0.007 HX 9"}
J=[(n,o,A,s) for n in X for o in("","ORW 2","ORW 1","ORW 1 ORG .6","ORW 1 ORG 1.6") for A in(4,6,8) for s in(1,2)]
D={}
with ThreadPoolExecutor(2) as e:
    for j,r in zip(J,e.map(lambda j:go(X[j[0]]+' '+j[1],j[2],j[3],2),J)):D.setdefault(j[:3],[]).append(r[:2])
for k,v in D.items():print(k,v)
