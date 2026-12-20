"""Exploratory. Paired local usage feedback during code allocation only."""
import numpy as np,pandas as pd
from run import ROOT,mat,clip
def sim(seed,shared):
    r=np.random.default_rng(seed);pair=r.choice(1600,800,False)
    a=pair//40;b=pair%40;y=r.integers(16,size=800)
    cols=np.argsort(np.random.default_rng(3000+seed).random((40,200)),axis=1)[:,:20]
    if shared:
        u=np.random.default_rng(seed+5555).random((10,200)).argsort(1)[:,:shared]
        cols=np.array([np.r_[u[j//4],np.setdiff1d(cs,u[j//4],assume_unique=True)[:20-shared]] for j,cs in enumerate(cols)])
    q=cols[b]; noise=r.gumbel(size=(800,20,8))
    pref=(np.arange(8)==r.integers(8,size=200)[q][...,None])
    mask=mat((q[:,:,None]*8+np.arange(8)).reshape(800,-1),1600)
    for bias in (0,np.log(9)):
     base=noise+pref*bias
     for beta in (0,.1,.3):
        cnt=np.zeros((200,8));ids=np.empty((800,20),int)
        for i,qs in enumerate(q):
            j=(base[i]-beta*cnt[qs]).argmax(1)
            ids[i]=qs*8+j
            cnt[qs,j]+=1
        W=mat(ids,1600)
        X=clip((mat(a[:,None],40).T@W).tocsr())[a].multiply(mask).tocsr()
        assert (X.multiply(W).sum(1).A1==20).all()
        h=(X@W.T).toarray()
        wrong=(y[:,None]!=y[None,:])
        offered=a[:,None]==a[None,:]
        z=(h>=16)&wrong
        scores=np.stack([h[:,y==j].max(1) for j in range(16)],axis=1)
        yield dict(seed=seed,common=shared,preference=int(bias>0),beta=beta,
            concentration=(cnt.max(1).sum()/cnt.sum()),active=X.nnz/800,
            any_false=z.any(1).mean(),off_path=(z&~offered).any(1).mean(),uniform=(1/(scores>=16).sum(1)).mean(),
            margin=(20-np.where(wrong,h,-1).max(1)).mean())
data=[x for s in range(130,150) for k in (0,12) for x in sim(s,k)]
f=pd.DataFrame(data)
assert len(f)==240
f.to_csv(ROOT/'adapt.csv',index=False)
m=f.groupby(['common','preference','beta']).mean().drop(columns='seed')
m.to_csv(ROOT/'adapt_mean.csv')
print(m.round(5).to_string())
