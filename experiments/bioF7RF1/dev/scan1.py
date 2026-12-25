import sys;sys.path.insert(0,'/tmp');from sc import *
random.seed(3);A=set()
while len(A)<70:A.add(f"DP {random.choice([.2,.35,.6,1])} GL {random.choice([.1,.2,.3,.5])} HS {random.choice([.15,.3,.5])} HT {random.choice([50,100,200])} H0 {random.choice([15,30])} HG {random.choice([.5,1,2])} EP {random.choice([0,.3,.6,1])}")
run(sorted(A)+["DP .35 GL .2"],["WD 7 FK 4"],[1,2,3],25,lambda r:r[0]['fork']+r[0]['free'])
