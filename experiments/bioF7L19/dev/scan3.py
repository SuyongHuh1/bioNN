import sys;sys.path.insert(0,'/tmp');from scan import run
L="LM .95 WR 1 "
A=["CUT .1",L+"CUT .1"]+[L+f"BG 1 BT .5 CUT {c}" for c in (.1,.2,.3,.4)]+[L+f"BG 1 BT .5 MS .3 CUT {c}" for c in (.1,.2)]+[L+"BG 1 BT .7 CUT .1"]
run(["NP 8 CHK 4","NP 24 CHK 4"],A,range(900,906))
