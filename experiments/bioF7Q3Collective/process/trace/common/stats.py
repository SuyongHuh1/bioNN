"""Seed-paired analysis; never pool rollouts as independent replicates."""
import sys
from pathlib import Path
from statistics import NormalDist
import numpy as np
import pandas as pd
root=Path(sys.argv[1]);name=sys.argv[2]
n,lo={"dev":(4,68401),"test":(128,68501)}[name]
arms="TPXSDCHLJ"
d=pd.read_csv(root/(name+".csv"))
index=["arm","phase","r","world","delay","id","seed"]
assert len(d)==2592*n and not d.duplicated(index).any()
d=d.sort_values(index)
assert set(d.arm)==set(arms)
assert np.array_equal(d.seed.to_numpy().reshape(-1,n),np.broadcast_to(np.arange(lo,lo+n),(len(d)//n,n)))
assert (d["pair"]<=d["fork"]).where((d.phase>0)|(d.id<2),True).all()
assert ((d.chain<=d.through)&(d.through<=d.fork)&(d.fork<=d.pre)&(d.chain<=d.end)).all()
assert (d.query("phase==3 and r==86").groupby("arm").records.max()<=2494).all()
# Before the fork, both worlds receive identical observations. Even the read noise is paired.
early=d[d.phase<3]
cols=[k for k in d if k not in ["world","post","end","chain"]]
np.testing.assert_array_equal(early[early.world==1][cols].values,early[early.world==-1][cols].values)
a=early[(early.id==2)&(early.world==1)]
b=early[(early.id==2)&(early.world==-1)]
assert np.all(a.post.values+b.post.values<=4)
check=["slot","records","changes","heads","active","support","foreign","gone","items","ok","initial"]
assert np.array_equal(d[d.arm=="S"][check].values,d[d.arm=="L"][check].values)
allrows={key:q for key,q in d.groupby(index[:-1],sort=False)}
stats={}
def put(label,v):
    assert label not in stats
    x=np.asarray(v,dtype=float);assert x.shape==(n,)
    stats[label]=x
def diff(label,x,y):
    put(label,stats[x]-stats[y])
def row(arm,p,r=86,w=1,t=8,i=2):
    return allrows[arm,p,r,w,t,i]
def mean(qs,k):
    return np.mean([q[k].to_numpy() for q in qs],axis=0)
for arm in arms:
    def record(tag,v):put(arm+"."+tag,v)
    for phase in [0,1,2]:
        f=[row(arm,phase,i=i) for i in range(3)]
        tag=str(phase)+"."
        record(tag+"ABhidden",mean(f[:2],"hidden")/4)
        record(tag+"Chidden",f[2].hidden/7)
        record(tag+"Cbranch",f[2].branch/4)
        record(tag+"ABbranch",mean(f[:2],"branch")/4)
        record(tag+"BCp",mean(f[1:],"post")/4)
        record(tag+"Cp",f[2].post/4)
        record(tag+"CpMinus",row(arm,phase,w=-1).post/4)
        for k in ["active","records","support","direct","gone","heads","foreign","skipped","miss"]:
            record(tag+k,f[2][k])
        record(tag+"distinct",(np.diff(np.sort([q.slot for q in f[:(2 if phase==0 else 3)]],axis=0),axis=0)>0).all(axis=0))
        if phase==0:
            record("0.pair32",row(arm,phase,t=32).pair/64)
    for t in (0,2,8,32):
        f=[row(arm,1,t=t,i=i) for i in range(3)]
        for k in ["pre","pair","through"]:
            record(f"1.d{t}."+k,f[2][k]/64)
        record(f"1.d{t}.ABthrough",mean(f[:2],"through")/64)
    for r in [1,2,6,16,86]:
        q=row(arm,1,r)
        record(f"1.r{r}.branch",q.branch/4)
        record(f"1.r{r}.through",q.through/64)
        record(f"1.r{r}.ABbranch",mean([row(arm,1,r,i=i) for i in [0,1]],"branch")/4)
    for w,sgn in [(1,"+"),(-1,"-")]:
        q=row(arm,3,w=w)
        record(sgn+".initial",q.initial)
        record(sgn+".first4",q["first"]/4)
        record(sgn+".online",q.ok/q["items"])
        for k in ["records","keywrites","changes","heads","support","direct","gone","skipped","teach","active","borrow"]:
            record(sgn+"."+k,q[k])
        for r in [1,2,6,16,86]:
            f=[row(arm,3,r,w,i=i) for i in range(3)]
            record(f"{sgn}.r{r}.Cp",f[2].post/4)
            record(f"{sgn}.r{r}.ABp",mean(f[:2],"post")/4)
            record(f"{sgn}.r{r}.Cchain",f[2].chain/64)
        for t in (0,2,8,32):
            f=[row(arm,3,w=w,t=t,i=i) for i in range(3)]
            prefix=f"{sgn}.d{t}."
            for k in ["chain","end"]:
                record(prefix+"AB"+k,mean(f[:2],k)/64)
                record(prefix+"C"+k,f[2][k]/64)
            record(prefix+"pair",f[2].pair/64)
            record(prefix+"fraction",mean(f,"external")/(64*(t+3)))
        f=[row(arm,2,w=w,i=i) for i in range(3)]
        record(sgn+".beforeBCchain",mean(f[1:],"chain")/64)
        record(sgn+".beforeCchain",f[2].chain/64)
for arm in "TL":
    for k in ["1.Chidden","1.d8.through","2.BCp"]:
        diff("S-"+arm+"."+k,"S."+k,arm+"."+k)
diff("S-J.pair","S.1.d8.pair","J.1.d8.pair")
diff("BCgain","S.2.BCp","S.1.BCp")
diff("Closs","S.2.CpMinus","S.1.CpMinus")
for sign in "+-":
    diff(sign+"saved","D."+sign+".records","S."+sign+".records")
    for k in ["initial","first4","online","beforeCchain","d32.Cchain"]:
        diff(sign+"S-T."+k,"S."+sign+"."+k,"T."+sign+"."+k)
s=pd.DataFrame(stats,index=range(lo,lo+n))
rng=np.random.default_rng(20270107)
weights=np.stack([np.bincount(v,minlength=n) for v in rng.integers(0,n,(10000,n))])/n
bounds=[]
for i in range(0,len(s.columns),128):
    bounds.append(np.quantile(weights@s.iloc[:,i:i+128].to_numpy(),[.025,.975],axis=0))
lb,ub=np.column_stack(bounds)
table=pd.DataFrame({"mean":s.mean(),"low":lb,"high":ub})
table.to_csv(root/(name+"-results.csv"),index_label="metric",float_format="%.9g")
use=[k for k in s.columns if k in ["BCgain","Closs","+saved","-saved","S-J.pair"] or
     k.startswith(("S-","S.1.r","S.1.d","S.2.","S.+.d32","S.-.d32","S.+.r","S.-.r"))]
s[use].to_csv(root/(name+"-seed.csv"),index_label="seed",float_format="%.7g")
with open(root/(name+"-checks.txt"),"w") as f:
    def log(*v):print(*v,file=f)
    def test(title,high,delta=()):
        ok=True; passed=np.ones(n,bool)
        for k in list(high)+list(delta):
            v=table.loc[k]
            good=v.low>=.9 if k in high else v.low>0
            log(k,*(round(float(x),7) for x in v),bool(good))
            if k in high:passed&=stats[k]>=.90
            ok&=bool(good)
        z=NormalDist().inv_cdf(.975);p=passed.mean()
        e=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
        wilson=(p+z*z/(2*n)+np.array([-e,e]))/(1+z*z/n)
        log(title,"pass",ok,"descriptive joint >=.9 per seed (non-difference endpoints)",int(passed.sum()),n,"Wilson",wilson)
    log(name,"n",n,"rows",len(d),"paired pre-fork and causal control checks passed")
    test("H1",["S.1.Chidden"]+["S.1.d"+str(t)+"."+k for t in [8,32] for k in ["pair","through"]],
         ["S-"+a+"."+k for a in "TL" for k in ["1.Chidden","1.d8.through"]]+["S-J.pair"])
    test("H2",["S.2.BCp"],["BCgain","S-L.2.BCp"])
    log("Closs",*table.loc["Closs"].values,"negative transfer",bool(table.loc["Closs","high"]<0))
    for sign in "+-":
        test("H3"+sign,["S."+sign+".d"+str(t)+"."+k for t in [8,32] for k in ["pair","ABchain","Cchain","ABend","Cend"]]+
             ["S."+sign+".r86."+k for k in ["ABp","Cp"]])
        log(sign+"saved",*table.loc[sign+"saved"].values,"positive",bool(table.loc[sign+"saved","low"]>0))
        for arm in arms:
            series=[arm+(".2.Cp" if sign=="+" else ".2.CpMinus")]+[f"{arm}.{sign}.r{r}.Cp" for r in [1,2,6,16,86]]
            first=next((r for r,k in zip([0,1,2,6,16,86],series) if table.loc[k,"mean"]>=.9),None)
            log("first mean >=90%",sign,arm,first)

