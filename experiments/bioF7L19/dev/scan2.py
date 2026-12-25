import sys;sys.path.insert(0,'/tmp');from scan import run
L="LM .95 WR "
A=[L+"1",L+"1 BG 1 BT .5",L+"1 BG 2 BT .5",L+"1 BG 1 BT .5 MS .3",L+"2 BG 1 BT .5",L+"2 BG 1 BT .5 MS .3"]
run(["NP 8 CHK 4","NP 24 CHK 4","NP 16"],A,range(900,906))
