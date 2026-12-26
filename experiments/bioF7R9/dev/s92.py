import sys;sys.path.insert(0,'/tmp')
from s9 import *
P="NEWR 1 ES .4 VT 6 GI .5 GE 6 TF 400 FA .15 ETA .15 DP .1 NOI .02 EP .7 "
V={"base":"","strong stim":"ES .9","no fast inh":"GI 0","no slow inh":"GL 0","no inh":"GI 0 GL 0","no tired":"FA 0","no expect":"EP 0","old rule":"NEWR 0 DP 0","same delay":"DLY 0","cut A-B":"CUT 1","cut A-R":"CUT 2","GI2":"GI 2","target .00125":"HR .05 HP .00125 HX 9"}
J=[(n,A,s) for n in V for A in(2,4,8) for s in(1,2)]+[("base",A,s) for A in(3,5,12) for s in(1,2)]
with ThreadPoolExecutor(2) as e:R=dict(zip(J,e.map(lambda j:go(P+V[j[0]],j[1],j[2]),J)))
for n in V:print(f"{n:14s}",' | '.join(f"A{A} "+' '.join(f"{R[n,A,s]['r']}s{R[n,A,s].get('sil','-')}x{R[n,A,s].get('rat','-')}b{R[n,A,s].get('nB','-')}" for s in(1,2)) for A in((2,3,4,5,8,12) if n=='base' else (2,4,8))),flush=True)
