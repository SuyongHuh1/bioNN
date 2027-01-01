from pathlib import Path
import sys
import numpy as np
import pandas as pd
root=Path(sys.argv[1]);name=sys.argv[2]
n,lo={"loop-dev":(4,69301),"loop-test":(128,69401)}[name]
d=pd.read_csv(root/(name+".csv"),keep_default_na=False)
keys=["prior","age","L","loop","kind","mode","seed","j"]
assert len(d)==n*1728 and not d.duplicated(keys).any()
assert not d.erase.any()
assert not d.query("mode=='Z'").joint.any()
assert (d.query("kind=='F' and L>=2").joint+d.query("kind=='F' and L>=2").opposite<=1).all()
groups={k:g.sort_values(["seed","j"]) for k,g in d.groupby(keys[:6])}
out={}
def arr(q,k):
    a=q[k].to_numpy().reshape(n,8)
    assert np.array_equal(q.seed.to_numpy().reshape(n,8)[:,0],np.arange(lo,lo+n))
    return a
for prior in "NAB":
 for age in [0,1]:
    def put(x,k,value):
        key=f"{prior}{age}.{x}.{k}";assert key not in out
        out[key]=np.asarray(value,dtype=float)
    def group(label,policy="R",kind="F",how="N"):return groups[prior,age,label,policy,kind,how]
    for lag in [0,2,3,8,15,16,31,32]:
        v=group(lag)
        def avg(k,policy="R"):return arr(group(lag,policy),k).mean(axis=1)
        for k in ["pre","joint","swap","opposite","erase","distance","priorG"]:put(lag,k,avg(k))
        put(lag,"full",avg("full")/16)
        put(lag,"end",avg("last")/16)
        put(lag,"diff",avg("diff")/max(1,lag))
        put(lag,"activity",avg("changes")/max(1,2*(lag-1)))
        put(lag,"always",arr(v,"joint").min(axis=1))
        for m in "PY":
            put(lag,m,avg("joint",m))
            put(lag,"vs"+m,avg("joint")-avg("joint",m))
    for kind in "IR":
        a=group(32,"R",kind);b=group(32,"R",kind,"Z");c=group(32,"R",kind,"X");p=group(32,"P",kind)
        assert np.array_equal(arr(a,"joint"),arr(c,"swap"))
        def hold(q,k):return arr(q,k)[:,1:].mean(axis=1)
        for k in ["joint","old","gonly","pre"]:put(kind,k,hold(a,k))
        put(kind,"train",arr(a,"joint")[:,0])
        put(kind,"full",hold(a,"full")/32)
        put(kind,"last",hold(a,"last")/32)
        put(kind,"chosen",hold(a,"chosen")/2)
        put(kind,"spared",hold(a,"spared")/2)
        put(kind,"P",hold(p,"joint"))
        put(kind,"Ponly",hold(p,"gonly"))
        put(kind,"swap",hold(c,"swap"))
        put(kind,"clear",hold(b,"joint"))
        put(kind,"delta",hold(a,"joint")-hold(b,"joint"))
        put(kind,"always",arr(a,"joint")[:,1:].min(axis=1))
s=pd.DataFrame(out,index=np.arange(lo,lo+n))
rng=np.random.default_rng(20270110)
W=np.stack([np.bincount(v,minlength=n) for v in rng.integers(0,n,(10000,n))])/n
lb,ub=np.column_stack([np.quantile(W@s.iloc[:,i:i+128].to_numpy(),[.025,.975],axis=0) for i in range(0,s.shape[1],128)])
stats=pd.DataFrame({"mean":s.mean(),"low":lb,"high":ub})
stats.to_csv(root/(name+"-results.csv"),index_label="metric",float_format="%.9g")
cols=[k for k in out if k.split(".")[1] in ["31","32","I","R"] and k.split(".")[2] in ["joint","swap","opposite","gonly","always"]]
s[cols].to_csv(root/(name+"-seed.csv"),index_label="seed",float_format="%.7g")
with open(root/(name+"-checks.txt"),"w") as f:
    print("seeds",n,"rows",len(d),"paired swap/zero checks passed",file=f)
    print("prior+age test mean low high swapped low_swapped allEach mean_priorG_for_F pass",file=f)
    for a in "NAB":
      for age in [0,1]:
        for label in ["31","32","I","R"]:
          def row(k):return stats.loc[f"{a}{age}.{label}."+k]
          passed=row("joint").low>=.9 and row("swap").low>=.9
          if label in ["31","32"]:passed&=row("vsP").low>0 and row("vsY").low>0
          else:passed&=row("delta").low>0
          z=row("joint")
          print(a+str(age),label,*(round(t,7) for t in z.values),round(row("swap")["mean"],7),
                round(row("swap").low,7),round(row("always")["mean"],7),
                row("priorG")["mean"] if label.isdigit() else "-",bool(passed),file=f)
