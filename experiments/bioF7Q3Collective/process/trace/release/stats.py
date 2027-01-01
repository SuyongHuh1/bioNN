import numpy as np
import pandas as pd
from pathlib import Path
from statistics import NormalDist
import sys
out=Path(sys.argv[1]);name=sys.argv[2]
d=pd.read_csv(out/(name+".csv"),keep_default_na=False)
n,low={"dev":(4,69001),"test":(128,69101)}[name]
L=[0,1,2,4,8,16,32]
idx=["L","age","kind","n","mode","seed"]
assert len(d)==n*406 and not d.duplicated(idx).any()
d=d.sort_values(idx)
assert np.array_equal(d.seed.to_numpy().reshape(-1,n),np.tile(np.arange(low,low+n),(406,1)))
assert (d.clearF==0).all() and (d.clearG==0).all()
assert (d.err<2e-6).all() and (d.query('mode=="Z"')["all"]==0).all()
assert (d.query('kind=="I" and n==0')["all"]==0).all()
groups={k:q.set_index("seed") for k,q in d.groupby(idx[:-1],sort=False)}
rows={}
for lag in L:
 for age in [0,1]:
    def get(kind="B",r=0,m="N"):return groups[(lag,age,kind,r,m)]
    def add(k,x):
        key=f"{age}.{lag}.{k}";assert key not in rows
        rows[key]=np.asarray(x,dtype=float)
    r=get()
    for k in ["pre","old","f","swapF","clearF","dz","theory","lost","sep","hist2","direct"]:add(k,r[k])
    add("singleF",r.hits/2);add("fullF",r.chain/16);add("lastF",r.end/16)
    add("f-cut",r.f-r.clearF)
    if not age:
        a,b,c=get("I",1),get("I",1,"Z"),get("I",1,"X")
        add("gain",a.bias);add("gainZ",b.bias);add("gainX",c.bias)
        add("gain-cut",a.bias-b.bias)
        assert np.allclose(b.bias,0,atol=1e-10) and np.allclose(a.bias,-c.bias,atol=1e-8)
    for kind,rounds in [("I",[1,6,16,64]),("R",[1,6,16,64,640])]:
        for t in rounds:
            a,b,c=get(kind,t),get(kind,t,"Z"),get(kind,t,"X")
            assert np.array_equal(a["all"],c.reverse) and np.array_equal(a.reverse,c["all"])
            assert np.array_equal(a.f,r.f)
            add(f"{kind}{t}",a["all"])
            add(f"{kind}{t}.pair",a.paired)
            if (kind,t) not in [("I",6),("R",640)]:continue
            add(kind+".cut",b["all"])
            add(kind+".swap",c.reverse)
            add(kind+".read0",a.clearG)
            add(kind+".delta",a["all"]-b["all"])
            add(kind+".changed",a.chosen/2)
            add(kind+".held",a.spared/2)
            add(kind+".branch",a.gpair)
            add(kind+".single",a.hits/4)
            add(kind+".full",a.chain/32)
            add(kind+".last",a.end/32)
s=pd.DataFrame(rows,index=np.arange(low,low+n))
rng=np.random.default_rng(20270109)
w=np.stack([np.bincount(a,minlength=n) for a in rng.integers(0,n,(10000,n))])/n
lb,ub=np.column_stack([np.quantile(w@s.iloc[:,i:i+128].to_numpy(),[.025,.975],axis=0)
                        for i in range(0,s.shape[1],128)])
tab=pd.DataFrame({"mean":s.mean(),"low":lb,"high":ub})
z=NormalDist().inv_cdf(.975)
def wilson(p):return (p+z*z/(2*n)-z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
tab["wilsonLow"]=[wilson(x) if all(s[k].isin([0,1])) and k.split(".")[2] in ["pre","old","f","swapF","lost","I6","R640","I","R"] else np.nan for k,x in tab["mean"].items()]
tab.to_csv(out/(name+"-results.csv"),index_label="metric",float_format="%.9g")
keys=[k for k in s if k.split(".",2)[-1] in ["f","swapF","I6","R640","gain","lost"]]
s[keys].to_csv(out/(name+"-seed.csv"),index_label="seed",float_format="%.6g")
with open(out/(name+"-checks.txt"),"w") as f:
    print("seeds",n,"rows",len(d),"max analytic error",d.err.max(),file=f)
    print("All paired direction, no-write, read-zero, write-zero and swap checks passed.",file=f)
    for age in [0,1]:
        print("age L read/swap/lower/pass I6/swap/lower/pass R640/swap/lower/pass gain/low/high/pass",file=f)
        for lag in L:
            key=f"{age}.{lag}."
            def row(k):return tab.loc[key+k]
            vals=[age,lag]
            for a,b,c in [("f","swapF","f-cut"),("I6","I.swap","I.delta"),("R640","R.swap","R.delta")]:
                floor=min(row(k)[j] for k in (a,b) for j in ("low","wilsonLow"))
                vals.extend([round(row(a)["mean"],6),round(row(b)["mean"],6),round(floor,6),floor>=.9 and row(c).low>0])
            if not age:
                r=row("gain")
                vals.extend([r["mean"],r.low,r.high,r.low>0 and row("gain-cut").low>0])
            print(*vals,file=f)
