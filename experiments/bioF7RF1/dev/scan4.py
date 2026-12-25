import sys;sys.path.insert(0,'/tmp');from sc import *
b="PRE 1 DP .1 GL .2 HS .3 HT 50 H0 30 HG 2 EP .8 ETA .05 GI 1"
A=["DP .35 GL .2",b,b+" HS 0",b+" EP 0",b.replace("PRE 1","PRE 0"),b+" ZAP 1",b+" SCR 2",b+" H0 50",b+" CAP 400",b+" HS .5",b+" HG 3"]
run(A,[f"WD 7 FK {k}" for k in(2,3,4,6)],range(1,9))
