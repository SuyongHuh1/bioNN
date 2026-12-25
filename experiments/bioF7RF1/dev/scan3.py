import sys;sys.path.insert(0,'/tmp');from sc import *
random.seed(9);A=set()
while len(A)<60:A.add(f"PRE {random.choice([0,1])} DP {random.choice([.1,.2,.35])} GL {random.choice([.1,.2,.3])} HS {random.choice([.3,.5])} HT {random.choice([50,80])} H0 {random.choice([15,30])} HG {random.choice([2,3,5])} EP {random.choice([.4,.6,.8])} ETA {random.choice([.05,.1])} GI {random.choice([.3,1])}")
A=sorted(A)+["PRE 1 DP .2 GL .1 HS .3 HT 50 H0 15 HG 2 EP .6","DP .2 GL .3 HS .3 HT 100 H0 30 HG 2 EP .6"]
run(A,["WD 7 FK 4"],[1,2,3,4],16,lambda r:2*r[0]['fork']+r[0]['free'])
