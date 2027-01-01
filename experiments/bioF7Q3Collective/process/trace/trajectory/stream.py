from pathlib import Path
import numpy as np
import pandas as pd
import sys
out=Path(sys.argv[1])
d=pd.read_csv(out/"stream.csv")
assert len(d)==49152 and not d.duplicated(["seed","arm","stage","i","k"]).any()
assert (d.loc[d.arm=="P","badskip"]==0).all()
assert (d.loc[d.arm=="T","skip"]==0).all()
d["who"]=np.where(d.i<2,"old","added")
d["variant"]=np.where(d.k>0,"novel","seen")
d["before"]=d.correct/d["count"]
g=d.groupby(["arm","stage","seed"])
op=g[["active","miss","writes","updates","before","far","skip","badskip"]].first()
def perf(group):
    a=d.groupby(group).agg(single=("single","mean"),chain=("whole","mean"),end=("last","mean"),both=("both","sum"),pairs=("pairs","sum"))
    assert (a.pairs>0).all()
    a["order"]=a.both/a.pairs
    a["single"]/=16
    a["chain"]/=256
    a["end"]/=256
    return a[["single","chain","end","order"]]
score=perf(["arm","stage","who","seed"])
v=perf(["arm","stage","who","variant","seed"])
rng=np.random.default_rng(20270106)
weights=np.array([np.bincount(x,minlength=64) for x in rng.integers(0,64,(10000,64))])/64
stats={}
for arm in "TPNF":
    ok=np.ones(64,dtype=bool)
    for stage in range(4):
        name=arm+str(stage)+"."
        a=op.loc[(arm,stage)]
        assert list(a.index)==list(range(68301,68365))
        ok&=a.miss.to_numpy()==0
        if stage:ok&=a.active.to_numpy()==(2 if stage==1 else 4)
        for col in a.columns:stats[name+col]=a[col].to_numpy()
        for who in (["old"] if stage<2 else ["old","added"]):
            s=score.loc[(arm,stage,who)]
            if stage==3:ok&=(s.chain.to_numpy()>=.90)&(s.order.to_numpy()>=.90)
            for col in s.columns:stats[name+who+"."+col]=s[col].to_numpy()
            for u in ("seen","novel"):
                stats[name+who+"."+u]=v.loc[(arm,stage,who,u)].chain.to_numpy()
    stats[arm+".joint"]=ok.astype(float)
for a in "TFN":
    stats["P-minus-"+a]=stats["P.joint"]-stats[a+".joint"]
s=pd.DataFrame(stats,index=range(68301,68365))
lo,hi=np.quantile(weights@s.to_numpy(),[.025,.975],axis=0)
tab=pd.DataFrame({"mean":s.mean(),"low":lo,"high":hi})
tab.to_csv(out/"stream-results.csv",float_format="%.9g",index_label="metric")
sel=[c for c in s if c.startswith("P") or c.endswith(".joint") or c.endswith(".active")]
s[sel].to_csv(out/"stream-seed.csv",float_format="%.8g",index_label="seed")
with (out/"stream-checks.txt").open("w") as f:
    print("pass",tab.loc["P.joint","low"]>=.9 and all(tab.loc["P-minus-"+a,"low"]>0 for a in "TFN"),file=f)
    print(tab.loc[sel].to_string(),file=f)

