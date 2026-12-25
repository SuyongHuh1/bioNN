import sys;sys.path.insert(0,'/tmp');from sc import *
random.seed(4);A=set()
while len(A)<110:A.add(f"PRE 1 DP {random.choice([.2,.4,.8,1.5])} GL {random.choice([.05,.1,.2,.3])} HS {random.choice([0,.15,.3,.5])} HT {random.choice([50,80,120])} H0 {random.choice([15,30])} HG {random.choice([.5,1,2])} EP {random.choice([0,.3,.6,1])}")
run(sorted(A)+["PRE 1 DP .8 GL .2"],["WD 7 FK 4"],[1,2,3],28,lambda r:r[0]['fork']+r[0]['free'])
