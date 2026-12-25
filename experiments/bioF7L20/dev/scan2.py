import sys;sys.path.insert(0,'/tmp');from scan20 import run
O="ONE 1 CX 0 IS 0 KU 0 BX 0 CUT .02 "
A=[O+f"LM {l} CO {c} SGD {g}" for l in (.5,.7,.85) for c in (4,8,16) for g in (0,1)]+[O+f"LM .7 CO 8 SGD 1 ET1 {e}" for e in (.03,.3)]+[O+"LM .7 CO 8 HEB 1"]
run(["NP 16 CHK 4"],A,range(900,903))
