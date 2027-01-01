import sys
from pathlib import Path
from math import sqrt
import numpy as np
import pandas as pd

out,kind=Path(sys.argv[1]),sys.argv[2]
d=pd.read_csv(out/(kind+".csv"))
seeds=list(range(68001,68005) if kind=="dev" else range(68101,68165))
n=len(seeds)
assert len(d)==n*1722 and sorted(d.seed.unique())==seeds
d['set']=np.where(d.variant==0,d.task,'novel')
group=['set','arm','profile','d','n']
keys=group+['seed']
assert not d.duplicated(keys+['i','pos','variant']).any()
assert (d.slot>=0).all() and (d.slot<d.active).all()
assert (d.loc[d.task=="open","hamming"]==1).all()
d["active_ok"]=(d.clean==1)&(d.miss==0)
d["both"]=(d.seq3==1)&(d.correct==1)
d["old"]=d.seq3.where(d.i<3)
d["recent"]=d.seq3.where(d.i>=d.n-3)
d["continuous"]=d.full.where(d.full>=0)
d["midrate"]=d.mid.where(d.mid>=0)/2
d["requests"]=d.request.where(d.arm.isin(["T","L"]))
d["teacher"]=d.teacher/3
d["split"]=d.used>1
d["collide"]=d.owner<0
d["events"]=d["n"]*1376
d["perWrite"]=d.cmp/d.events
d["touch"]=d.updates/d.events
d["joint"]=(d.active_ok)&(d.both)&(d.full!=0)
g=d.groupby(keys,sort=True)
r=g.agg(active=("active","first"),miss=("miss","first"),comp=("perWrite","first"),touch=("touch","first"),
        clean=("active_ok","first"),split=("split","mean"),choose=("correct","mean"),
        first=("first","mean"),seq3=("seq3","mean"),last=("last","mean"),full=("continuous","mean"),
        teacher=("teacher","mean"),mid=("midrate","mean"),old=("old","mean"),recent=("recent","mean"),
        request=("requests","mean"),allSelect=("correct","min"),allSeq=("seq3","min"),allFull=("continuous","min"),
        strong=("joint","min"))
# For 15 unseen prefixes, pair paths under the same prefix before seed averaging.
p=d.groupby(keys+["variant"])[["seq3","both"]].min().groupby(level=keys).mean()
r["pair"]=p.seq3
r["pairChoice"]=p.both
r=r.astype(float)
assert not r.index.duplicated().any()
rng=np.random.default_rng(20270104)
weights=np.array([np.bincount(row,minlength=n) for row in rng.integers(0,n,size=(10000,n))])/n
rows=[]
tests=[]
summary=[]
for k,t in r.groupby(level=group):
    assert list(t.index.get_level_values("seed"))==seeds
    v=t.to_numpy()
    lo,hi=np.quantile(weights@v,[.025,.975],axis=0)
    for j,col in enumerate(t.columns):
        if np.isnan(v[0,j]):continue
        rows.append((*k,col,v[:,j].mean(),lo[j],hi[j]))
table=pd.DataFrame(rows,columns=group+["metric","mean","lo","hi"]).set_index(group+["metric"])
def sub(task,arm="T",p="M",width=48,count=None):
    count=count or (12 if task in ["mix","seq"] else 2)
    return r.loc[(task,arm,p,width,count)]
def check(task,name,v,threshold,op="ge"):
    x=np.asarray(v,dtype=float)
    lo,hi=np.quantile(weights@x,[.025,.975])
    ok={"ge":lo>=threshold,"gt":lo>threshold,"le":hi<=threshold}[op]
    extra=""
    if set(x)<=set([0,1]):
        z=1.95996398454;t=x.mean()
        h=z*sqrt(t*(1-t)/n+z*z/(4*n*n))
        extra=" Wilson=[%.5f,%.5f]"%((t+z*z/(2*n)-h)/(1+z*z/n),(t+z*z/(2*n)+h)/(1+z*z/n))
    tests.append((task,bool(ok)))
    summary.append("%s %s %.6f [%.6f,%.6f] %s %.2f %s%s"%(task,name,x.mean(),lo,hi,op,threshold,ok,extra))
h=sub("hard")
check("hard","all",h.strong,.90)
for alt in ["A3","A20"]:check("hard","all-minus-"+alt,h.strong-sub("hard",alt).strong,0,"gt")
for task in ["seq","mix"]:
    a=sub(task)
    for col in ["clean","choose","seq3","full"]:check(task,col,a[col],.9 if col=="clean" else .95)
for col in ["choose","seq3"]:check("seq",col+"-minus-A20",sub("seq")[col]-sub("seq","A20")[col],0)
a=sub("open")
check("open","all",a.strong,.90)
for alt in ["X","random","K","zero"]:
    check("open","first-minus-"+alt,a["first"]-sub("open",alt)["first"],0,"gt")
v=sub("novel")
check("novel","pair",v.pair,.9)
check("novel","request",v.request,.01,"le")
table.to_csv(out/(kind+"-results.csv"),float_format="%.9g")
compact={task+"_"+tag:sub(task)[tag] for task in ["hard","seq","mix","open","novel"] for tag in ["active","miss","clean","choose","seq3","full","strong","pair","request"]}
for t in ["hard","seq","open"]:
    compact[t+"_A20"]=sub(t,"A20").seq3
pd.DataFrame(compact).to_csv(out/(kind+"-seed.csv"),float_format="%.8g")
with (out/(kind+"-checks.txt")).open("w") as f:
    print("seeds",n,"rows",len(d),file=f)
    print(*summary,sep="\n",file=f)
    for task in ["hard","seq","mix","open","novel"]:
        print(task,"PASS" if all(v for t,v in tests if t==task) else "FAIL",file=f)
    print("profile M, 48d T",file=f)
    for t in ["hard","seq","mix","open","novel"]:
        print(t,sub(t).mean().round(6).to_dict(),file=f)

