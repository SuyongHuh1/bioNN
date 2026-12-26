import sys;sys.path.insert(0,'/tmp')
import s10; from s10 import *
s10.B=''
F=" GL 0 HR 0 SZ 48 NEWR 1 NOI .02 ES .4 EP .6"
V=dict(a="W0 .009193 TX 4 TA 7.266 TB 6.531 PC 1 TH 1.751 VT 9.74 SC .5753 DM 26 GE 7.604 GI .3 ETA .03785 DP .0345 FA .1305 TF 153.6",
 r="W0 .01 TX 4 TA 7 TB 7 PC 1 TH 1.6 VT 10 SC .6 DM 26 GE 7 GI .3 ETA .04 DP .035 FA .13 TF 150",
 r2="W0 .01 TX 4 TA 7 TB 7 PC 1 TH 1.6 VT 10 SC .5 DM 26 GE 8 GI .3 ETA .04 DP .035 FA .13 TF 150",
 r3="W0 .01 TX 4 TA 7 TB 7 PC 1 TH 1.6 VT 10 SC .5 DM 26 GE 8 GI .3 ETA .04 DP .045 FA .13 TF 150")
def f(k):
    v=[]
    for s in range(31,39):
        x=V[k]+F;c=go(CH,x,s);c=sum(c[3:])/3 if c else -1
        v.append([c]+[(go(X(A),x,s)or[-1])[-1] for A in(8,2)])
    print(k,[round(sum(t[i] for t in v)/8,1) for i in range(3)],[tuple(map(round,t)) for t in v],flush=True)
with ThreadPoolExecutor(2) as e:list(e.map(f,V))
