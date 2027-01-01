from pathlib import Path
import sys
import numpy as np
import pandas as pd
out=Path(sys.argv[1])
d=pd.read_csv(out/"choice.csv")
key=["seed","arm","ranked","rounds","delay","side"]
assert len(d)==64*3*2*4*2*2 and not d.duplicated(key).any()
assert np.array_equal(np.sort(d.seed.unique()),np.arange(68701,68765))
assert (d.groupby(["seed","arm","side","rounds"]).records.nunique()==1).all()
for c,k in {"old":8,"new":2,"seen":2,"reverse":2,"branch":64,"chain":32,"last":32,"flip":32,"fliplast":32}.items():
    d[c]=d[c]/k
    assert d[c].between(0,1).all()
assert (d.new+d.reverse<=1).all() and (d.chain+d.flip<=1).all()
assert (d.query("ranked==0").probes==0).all()
assert (d.query("rounds==0").groupby(["seed","arm","ranked","delay"]).new.mean()<=.5).all()
d["priorityAligned"]=np.where(d.side==0,d.A<d.B,d.B<d.A)
d["perstep"]=d.seqprobes/(192*(d.delay+3))
s={}
for (arm,rank,r,length),v in d.groupby(["arm","ranked","rounds","delay"]):
    pre=f"{arm}{rank}.r{r}.d{length}."
    u=v.groupby("seed").mean(numeric_only=True)
    for k in ["new","reverse","old","seen","branch","chain","last","flip","fliplast","records","retained","probes","calls","ties","perstep","seqcalls","seqties"]:
        s[pre+k]=u[k].to_numpy()
    if length==32 and r==86:
        for a in (False,True):
            sub=v[v.priorityAligned==a]
            if len(sub)==64 and sub.seed.nunique()==64:
                for k in ["new","retained","calls","ties","probes","records"]:
                    s[pre+k+(".aligned" if a else ".other")]=sub.sort_values("seed")[k].to_numpy()
for arm in "SDH":
    for k in ["new","chain","reverse"]:
        s[arm+".vsPriority."+k]=s[arm+"1.r86.d32."+k]-s[arm+"0.r86.d32."+k]
        s[arm+".vsBefore."+k]=s[arm+"1.r86.d32."+k]-s[arm+"1.r0.d32."+k]
s=pd.DataFrame(s,index=range(68701,68765))
rng=np.random.default_rng(20270108)
W=np.stack([np.bincount(x,minlength=64) for x in rng.integers(0,64,(10000,64))])/64
lo,hi=np.quantile(W@s.to_numpy(),[.025,.975],axis=0)
table=pd.DataFrame({"mean":s.mean(),"low":lo,"high":hi})
table.to_csv(out/"choice-results.csv",index_label="metric",float_format="%.8g")
keep=[k for k in s if ".r86.d32." in k and k.rsplit(".",1)[-1] in ["new","reverse","old","seen","branch","chain","flip","records","retained","perstep"]]
s[keep].to_csv(out/"choice-seed.csv",index_label="seed",float_format="%.7g")
with open(out/"choice-checks.txt","w") as f:
    print("64 paired seeds, rows",len(d),file=f)
    for a in ["S0","S1","D0","D1","H0","H1"]:
        keys=[a+".r86.d32."+k for k in ["new","chain","old","seen"]]
        print(a,"pass",bool((table.loc[keys,"low"]>=.90).all()),file=f)
        print(table.loc[keys+[a+".r86.d32."+k for k in ["reverse","flip","branch","retained","perstep"]]].to_string(),file=f)
    for ref in ["vsBefore","vsPriority"]:
        q=table.loc["D."+ref+".new"]
        print(ref,"lower > 0",bool(q.low>0),*q.values,file=f)
