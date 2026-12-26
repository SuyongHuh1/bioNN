import sys;sys.path.insert(0,'/tmp');from s63 import *
run(["NA 2 NB 2","NA 4 NB 2"]+[cell(a,2,k) for a in(2,4,8) for k in(1,2,4)],range(1,5))
