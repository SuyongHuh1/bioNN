import sys;sys.path.insert(0,'/tmp');from scan20 import run
O="ONE 1 CX 0 IS 0 KU 0 LM .7 CUT .02 SGD 1 "
A=[O+f"NZ {n} FZ {f} BX {b}" for n,f,b in ((1,.2,.03),(.1,.2,.03),(1,0,.03),(.1,0,.03),(.01,0,0),(.1,.2,0),(1,0,0))]
A+=["LM .95 CUT .1 WR 1 BG 1 BT .5 "+x for x in ("NZ .1","IS 0 KU 0","NZ .1 IS 0 KU 0","NZ .1 FZ 0 IS 0 KU 0")]
run(["NP 16 CHK 4"],A,range(900,904))
