import sys;sys.path.insert(0,'/tmp');from scan import run
L="LM .95 WR "
run(["NP 8 CHK 4","NP 16 CHK 4"],["",L+".1",L+".1 BG 1",L+".1 BG 1 BT .3",L+".1 BG 1 BT .5",L+".1 BG 1 BT .7",L+".3",L+".3 BG 1 BT .5",L+"1 BG 1 BT .5",L+".3 BG 1 BT .5 MS 1",L+"1 BG 1 BT .5 MS 1",L+"1 BG 1 BT .5 MS .3"],range(900,906))
