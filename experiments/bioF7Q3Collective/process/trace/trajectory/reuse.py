from pathlib import Path
import sys
import pandas as pd
import numpy as np
out=Path(sys.argv[1])
d=pd.read_csv(out/"reuse.csv")
assert len(d)==16384 and not d.duplicated(["seed","arm","after","k","i"]).any()
d["source"]=np.where(d.k==0,"old","variant")
assert (d.both<=d.pairs).all() and (d.single<=16).all() and (d.whole<=d["last"]).all()
g=d.groupby(["arm","after","source","seed"])
s=g.agg(single=("single","mean"),whole=("whole","mean"),end=("last","mean"),both=("both","sum"),
        pairs=("pairs","sum"),active=("active","first"),miss=("miss","first"),slots=("assigned","mean"))
s["single"]=s.single/16
s["whole"]=s.whole/256
s["end"]=s.end/256
s["order"]=s.both/s.pairs
assert (s.pairs>0).all()
rng=np.random.default_rng(20270105)
weights=np.array([np.bincount(row,minlength=64) for row in rng.integers(0,64,(10000,64))])/64
data={}
def add(name,v):
    assert list(v.index)==list(range(68201,68265))
    data[name]=v.to_numpy(dtype=float)
for arm in ["T","random","O","table"]:
    for after in [0,1]:
        for src in ["old","variant"]:
            frame=s.loc[arm,after,src]
            name=f"{arm}.{after}.{src}"
            for k in ["single","whole","end","order","active","miss","slots"]:
                if arm=="table" and k in ["active","miss","slots"]:continue
                add(name+"."+k,frame[k])
            if arm=="T":add(name+".minusRandom",frame.whole-s.loc["random",after,src].whole)
b=s.loc["T",1,"old"];c=s.loc["T",1,"variant"]
add("joint",(b.active==2)&(b.miss==0)&(b.whole>=.9)&(c.whole>=.9))
values=pd.DataFrame(data,index=range(68201,68265))
lo,hi=np.quantile(weights@values.to_numpy(),[.025,.975],axis=0)
res=pd.DataFrame({"mean":values.mean(),"low":lo,"high":hi})
keep=[k for k in data if k.startswith("T.") or k=="joint"]
values[keep].to_csv(out/"reuse-seed.csv",index_label="seed",float_format="%.8g")
res.to_csv(out/"reuse-results.csv",index_label="metric",float_format="%.9g")
with (out/"reuse-checks.txt").open("w") as f:
    for src in ["old","variant"]:
        a=f"T.0.{src}."
        print(src,all(res.loc[a+k,"low"]>=.9 for k in ["whole","single","order"]) and res.loc[a+"minusRandom","low"]>0,file=f)
    print("integration",res.loc["joint","low"]>=.90,file=f)
    print(res.loc[keep].to_string(),file=f)

