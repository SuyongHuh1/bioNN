import sys;sys.path.insert(0,'/tmp')
import s10; from s10 import *
s10.B=''
R="GL 0 HR 0 SZ 48 NEWR 1 NOI .02 ES .4 EP .6 W0 .01 TX 4 TA 7 TB 7 PC 1 TH 1.6 VT 10 SC .6 DM 26 GE 7 GI .3 ETA .04 DP .035 FA .13 TF 150 "
D=dict(base="",fastlearn="ETA .15 DP .13",slowlearn="ETA .02 DP .0175",DM10="DM 10",DM18="DM 18",DM40="DM 40",W0="W0 .034",wire="PC .79",leak="TA 3.4 TB 6.3",th="TH 1.33",vt="VT 6 GI .5",tired="FA .15 TF 400",EP0="EP 0",EP3="EP .3",EP9="EP .8",same="DLY 0",cut="CUT 1",strong="ES .9",noFA="FA 0",sz32="SZ 32",)
def f(k):
    v=[]
    for s in(41,42,43):
        x=R+D[k];c=go(CH,x,s);c=sum(c[3:])/3 if c else -1
        a=go(X(8),x,s);v.append((c,a[-1] if a else -1))
    print(f'{k:10s}',[round(sum(t[i] for t in v)/3) for i in(0,1)],[tuple(map(round,t)) for t in v],flush=True)
def o(j):
    n,w,s=j;o=subprocess.run([EXE,str(s)]+(w+' '+R).split(),capture_output=True,text=True).stdout.splitlines();L=[l.split(',') for l in o];m=max(int(l[2]) for l in L)
    print(n,s,m,[(l[1],l[3],round(100*float(l[4])),round(100*float(l[5]))) for l in L if int(l[2])==m and l[1]!='slow'],flush=True)
with ThreadPoolExecutor(2) as e:
    list(e.map(o,[(n,w,s) for n,w in(('mem32','WD 3 BIG 2 NE 960'),('xor32','WD 3 BIG 1 NE 672'),('seq','WD 3 BIG 3 NE 960'),('time','WD 1 NE 624'),('A12',X(12)),('A5',X(5)),('chain',CH)) for s in(41,42)]))
    list(e.map(f,D))
