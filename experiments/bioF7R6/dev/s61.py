import sys;sys.path.insert(0,'/tmp');from s6 import *
run([""]+[f"LI 1 IM {m} IF {f}" for m in(.3,1,3) for f in(0,1)]+["LI 1 IM 3 IF 1 IT 10","EP .8","EP .8 LI 1 IM 1 IF 1"],[1,2])
