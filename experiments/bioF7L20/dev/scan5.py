import sys;sys.path.insert(0,'/tmp');from scan20 import run
L="LM .95 CUT .1 WR 1 "
A=[L+"BG 1 BT .5"]+[L+f"BG 3 BT {b}" for b in (0,.3,.5,.7)]+[L+"BG 1 BT .5 BX .015",L+"BG 1 BT .5 BX 0"]
run(["NP 24 CHK 4","NP 16"],A,range(900,904))
