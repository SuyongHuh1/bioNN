import numpy as np, scipy, pandas as pd
from scipy.sparse import csr_matrix
from scipy.stats import binom
from pathlib import Path
ROOT=Path(__file__).parent
def mat(idx,width):
    n,k=idx.shape
    return csr_matrix((np.ones(n*k,dtype=np.int32),(np.repeat(np.arange(n),k),idx.ravel())),shape=(n,width))
def clip(x):
    x.data[:]=1
    return x
def dataset(seed,n,width,c,sharing,shared=0,reuse=0):
    g=np.random.default_rng(seed)
    pair=g.choice(1600,800,False);a=pair//40;b=pair%40;y=g.integers(16,size=800)
    # Sensory columns nested across widths at fixed n by common ranks where possible.
    cols=np.argsort(np.random.default_rng(3000+seed).random((40,width)),axis=1)[:,:n]
    if shared:
        # Groups of four B symbols share exactly these core columns.
        u=np.random.default_rng(seed+5555).random((10,width)).argsort(1)[:,:shared]
        cols=np.array([np.r_[u[j//4],np.setdiff1d(cs,u[j//4],assume_unique=True)[:n-shared]] for j,cs in enumerate(cols)])
    key=pair if sharing=='prefix' else b*16+y
    _,first,inv=np.unique(key,return_index=True,return_inverse=True)
    cand=cols[b[first]]
    ids=cand*c+np.random.default_rng(4000+seed).integers(c,size=cand.shape)
    if reuse:
        r=np.random.default_rng(seed+6666)
        fav=r.integers(c,size=width)
        ids=np.where(r.random(ids.shape)<reuse,cand*c+fav[cand],ids)
    W=mat(ids,width*c)
    adj=mat(a[:,None],40).T@W[inv]
    act=clip(adj.tocsr())
    sensed=mat((cols[b,:,None]*c+np.arange(c)).reshape(800,-1),width*c)
    X=act[a].multiply(sensed).tocsr()
    assert (X.multiply(W[inv]).sum(axis=1).A1==n).all()
    return X,W,ids,y[first],y,inv
def runmain():
    rows=[];details=[]
    for seed in range(100,110):
     for n,width in [(20,200),(40,200),(40,400),(80,200),(80,800)]:
      for c in (8,16):
       for sh in ['prefix','suffix']:
        X,W,ids,labels,y,inv=dataset(seed,n,width,c,sh)
        g=np.random.default_rng(seed+10500)
        u=g.random(X.nnz);times=g.random(X.nnz)
        ix=np.arange(len(y)); eye=np.eye(16,dtype=np.int32)[labels]
        for d in (0,.1,.2):
            S=X.copy();S.data[u<d]=0;S.eliminate_zeros()
            h=(S@W.T).toarray()
            target=h[ix,inv]
            # Aggregation at output: any branch to a label can drive that label.
            votes=np.stack([h[:,labels==z].max(axis=1) for z in range(16)],axis=1)
            good=votes[ix,y]; votes[ix,y]=-1; bad=votes.max(axis=1);votes[ix,y]=good
            margin=good-bad;top=votes.max(1);ties=(votes==top[:,None]).sum(1)
            # Exact first-crossing times without per-candidate independent jitter.
            rr,cc=np.where(h>=n*7//10)
            stamp=np.full((800,W.shape[0]),np.inf)
            active=np.full((800,X.shape[1]),np.inf)
            active[np.repeat(ix,np.diff(X.indptr)),X.indices]=np.where(u<d,np.inf,times)
            ar=np.sort(active[rr[:,None],ids[cc]],axis=1)
            for q in (70,75,80):
                t=n*q//100
                ok=votes>=t;count=ok.sum(1)
                uniform=(good>=t)/np.maximum(1,count)
                best=((good>=t)&(margin>=0))/ties
                stamp[rr,cc]=ar[:,t-1]
                fast=stamp.min(1)
                early=((stamp==fast[:,None]) & np.isfinite(fast[:,None])).astype(np.float32)@eye.astype(np.float32)>0
                speed=early[ix,y]/np.maximum(1,early.sum(1))
                assert (early.any(1)==(count>0)).all()
                solo=binom.sf(t-1,n,1-d)
                r=dict(seed=seed,N=n,columns=width,cells=c,encoding=sh,drop=d,q=q,branches=len(ids),active=X.nnz/800,
                  miss=(target<t).mean(),exact_miss=1-solo,false_gate=(bad>=t).mean(),wrong_only=((bad>=t)&(good<t)).mean(),
                  silent=(top<t).mean(),mixed=((bad>=t)&(good>=t)).mean(),rescued=((target<t)&(good>=t)).mean(),
                  margin_pos=(margin>0).mean(),margin_zero=(margin==0).mean(),margin_neg=(margin<0).mean(),
                  uniform=uniform.mean(),first=speed.mean(),strongest=best.mean())
                for k in (1,2,3):r['hybrid_L'+str(k)]=r['first']*solo**(k+1)
                rows.append(r)
                if seed==100 and c==8 and n==20 and sh=='prefix' and q==80:
                    details.extend(zip(ix,d+np.zeros(800),target,good,bad,margin,uniform,speed,best))
    pd.DataFrame(rows).to_csv(ROOT/'grid.csv',index=False)
    pd.DataFrame(details,columns='trial drop target_hits correct_label_max other_label_max margin uniform first strongest'.split()).to_csv(ROOT/'example.csv',index=False)
if __name__=='__main__': runmain()
