from pathlib import Path
import sys
import numpy as np
import pandas as pd

out=Path(sys.argv[1])
d=pd.read_csv(out/"swap.csv").sort_values(["seed","w","t","flip"])
assert len(d)==2048 and not d.duplicated(["seed","w","t","flip"]).any()
assert np.array_equal(d.seed.unique(),np.arange(67001,67257))
a,b=[d.loc[d.flip==i].reset_index(drop=True) for i in [0,1]]
assert (a[["seed","w","t"]]==b[["seed","w","t"]]).all().all()
sign=a.w*a.t
def avg(x):
    return np.asarray(x,float).reshape(256,4).mean(axis=1)
def j(x):
    return avg(sign*x)
def within(x,t=1):
    return 2*avg((sign==t)*x)
s={}
for p,c in [("R","r"),("W","wgt")]:
    s[p+".original"]=j(a[c])
    s[p+".swapped"]=j(b[c])
    s[p+".diff"]=j(a[c]-b[c])
    s[p+".HI.before"]=j(a[p.lower()+"hi"])
    s[p+".HI.after"]=j(b[p.lower()+"hi"])
for name,z in [("original",a),("swapped",b)]:
    for desc,t in [("match",1),("other",-1)]:
        for who in ["b","c"]:
            s[name+"."+desc+"."+who]=within(z[who]==2,t)
for desc,t in [("match",1),("other",-1)]:
    s["R6."+desc]=within(a.ok,t)
for name,v in [("active",a.direct),("full2",a.full==2),("shared2",a.shared==2),
               ("gates_with",a.full!=2),("gates_without",a.shared!=2),
               ("reopen",(a.full==2)&(a.shared!=2))]:
    s["direct."+name]=avg(v)
s["direct.Jnormal"]=j(a.normal)
s["direct.Jhide"]=j(a.hide)
s["direct.change"]=j(a.hide-a.normal)
for tag,key in [("p","pre"),("n","now"),("r","rest")]:
    s["B."+key]=within(a[key])
    s["B."+key+".competitor1"]=within(a[tag+"comp"]==1)
    s["B."+key+".direct"]=within(a[tag+"dir"])
s["B.fail"]=within(a.b!=2)
s["B.failNonPositive"]=within((a.b!=2)&(a.now<=0))
s["B.matchAfter"]=within(a.b==2)
s["B.matchRest"]=within(a.b5==2)
s["B.lost"]=within((a.b==2)&(a.b5!=2))
s["B.gain"]=within((a.b!=2)&(a.b5==2))
seed=pd.DataFrame(s,index=a.seed.unique())
seed.to_csv(out/"swap-seed.csv",index_label="seed",float_format="%.8g")
draw=np.random.default_rng(20270103).integers(0,256,size=(10000,256))
wts=np.array([np.bincount(x,minlength=256) for x in draw])/256
lo,hi=np.quantile(wts@seed.to_numpy(),[.0125,.9875],axis=0)
tab=pd.DataFrame({"mean":seed.mean(),"low97.5":lo,"high97.5":hi})
tab.to_csv(out/"swap-summary.csv",float_format="%.10g")
with (out/"swap-report.txt").open("w") as f:
    for p in ["R","W"]:
        passed=tab.loc[p+".original","low97.5"]>0 and tab.loc[p+".swapped","high97.5"]<0 and tab.loc[p+".diff","low97.5"]>0
        print(p,"swap",bool(passed),file=f)
    print(tab.to_string(float_format=lambda x:f"{x:.8g}"),file=f)
    for change in [True,False]:
        z=a[(sign==1)&((a.b==2)==change)]
        print("match B2",change,"cases",len(z),"mean old-now-rest",z[["pre","now","rest"]].mean().values,file=f)
