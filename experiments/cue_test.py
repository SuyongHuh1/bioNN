"""Exact expected success after one success for the original random-cue task.
Training prefix: 128 independent episodes, discarding successes, then one forced success.
Each key is (stage,cue). The observed next cue is exogenous. Equal delay ties
choose uniformly among distinct actions with shortest route. Missing entries guess.
"""
import numpy as np, csv
from memory_test import wave
data=[]
for d in (8,12,20):
 for seed in range(256):
    rng=np.random.default_rng(1000+seed)
    rule=rng.integers(2,size=d)
    x=rng.integers(2,size=(129,d));a=rng.integers(2,size=x.shape)
    a[-1]=x[-1]^rule
    goal=2*d;dead=goal+1
    G=set()
    for j in range(129):
        success=(a[j]==(x[j]^rule)).all()
        if success and j<128:continue
        for i in range(d):
            v=2*(i+1)+int(x[j,i+1]) if i<d-1 else (goal if success else dead)
            G.add((2*i+int(x[j,i]),int(a[j,i]),v))
    dist,_=wave(G,goal)
    prob=np.full((d,2),.5)
    for u in range(2*d):
        if u not in dist:continue
        opts={b for k,b,v in G if k==u and dist.get(v,goal+2)+1==dist[u]}
        prob[u//2,u%2]=int((rule[u//2]^(u%2)) in opts)/len(opts)
    data.append((d,seed,len(G),prob.mean(axis=1).prod(),.75**d,prob[np.arange(d),x[-1]].prod(),1.))
for d in (8,12,20):print(d,np.mean([r[2:] for r in data if r[0]==d],axis=0))
with open('cue.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['depth','seed','edges','new_all','new_positive','repeat_all','repeat_positive']);w.writerows(data)
