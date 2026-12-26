import sys;sys.path.insert(0,'/tmp');from s63 import *
c=cell(8,2,4)
run([c+f" HX {h} HP {p} DP {d}" for h in(0,.3,.8) for p in(.0025,.00125) for d in(.0583,.015)]+[c+" HX .8 DP .015",c+" HX .3"],[1,2,3])
