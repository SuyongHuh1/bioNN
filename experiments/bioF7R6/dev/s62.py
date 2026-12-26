import sys;sys.path.insert(0,'/tmp');import s6;from s6 import *
s6.A="WD 6 PRE 1 DP .8 GL .2 NE 1000 "
run(["","ORA 3"]+["ORA 3 OQ "+q for q in(".03",".1",".2")]+["ORA 3 OC .4","ORA 3 OC .7","ORA 1","ORA 3 OAT 12","ORA 3 OAT 8","ORA 3 OJ 3","ORA 3 OC .4 OQ .1","ORA 3 FL 1 W0 .02 KS 30 WS .8 HM 3 LO -5 HR .02 TGT .0005"],[1,2,3])
