import sys;sys.path.insert(0,'/tmp')
from s10 import *
random.seed(4);C=random.choice
run([f"DM {C([22,26,30,36])} EP {C([.5,.55,.6,.65,.7])} GE {C([3,4,5,6,8])} GI {C([.35,.5,1,1.5])} ES {C([.37,.4,.43])} ETA {C([.02,.03,.05,.08])} DP {C([.01,.02,.03,.05,.08])} FA {C([.05,.15,.3])} TF {C([60,100,400])} NOI .02" for _ in range(260)],3,(50,72))
