import sys;sys.path.insert(0,'/tmp');from s63 import *
c=cell(8,2,4)
run([c+x for x in(" HP .0025"," HP .00125"," HP .0006"," DP .03"," DP .015"," HP .0025 DP .03"," HP .00125 DP .03"," HP .00125 DP .015"," GI .8"," GI 1.6"," HR .03"," HR .03 HP .0025"," CAP 400")]+[cell(8,2,8)+" HP .0025"]+[cell(4,2,4)+x for x in(" HP .0025"," DP .03")],[1,2,3,4])
