import sys;sys.path.insert(0,'/tmp');from scan20 import run
O="ONE 1 CX 0 IS 0 KU 0 BX 0 CUT .02 CO 8 SGD 1 "
A=[O+f"LM {l} ET1 {e}" for l in (.5,.85) for e in (.3,.6)]+[O+f"LM .95 HET {h} HP {p} ET1 {e}" for h,p in ((.5,0),(.25,0),(1,1),(.5,.3)) for e in (.1,.3,.6)]
run(["NP 16 CHK 4"],A,range(900,903))
