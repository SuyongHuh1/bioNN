"""Second cue via shared plus private columns. No oracle access at readout."""
import numpy as np,pandas as pd
from pathlib import Path
def sample(seed,n,c,ov,trials=256):
    rng=np.random.default_rng(seed+85000)
    a=round(n*ov); b=n-a; K=16
    # shared columns have candidate-specific cell codes; private columns disjoint
    code=rng.integers(c,size=(trials,K,a))
    truth=rng.integers(K,size=trials)
    ix=np.arange(trials)
    # draw a random order before the second cue
    order=rng.random((trials,K)).argsort(1).argsort(1)
    delay=rng.random((trials,a,c))
    drop=rng.random((trials,a,c))
    private_delay=rng.random((trials,b));private_drop=rng.random((trials,b))
    idx=(ix[:,None,None],np.arange(a),code)
    for k in (1,2,4,8,16):
        keep=order<k; alive=keep[ix,truth]
        on=np.zeros((trials,a,c),bool)
        i,j=np.where(keep)
        on[i[:,None],np.arange(a),code[i,j]]=True
        for d in [0,.2]:
            shared=np.where(on&(drop>=d),delay,np.inf)[idx]
            private=np.full((trials,K,b),np.inf)
            private[ix,truth]=np.where(alive[:,None]&(private_drop>=d),private_delay,np.inf)
            arr=np.concatenate([shared,private],axis=2)
            hits=np.isfinite(arr).sum(2); arr.sort(axis=2)
            for q in (70,80):
                t=q*n//100
                first=arr[:,:,t-1]; earliest=first.min(1)
                winners=(first==earliest[:,None])&np.isfinite(first)
                cross=hits>=t
                top=hits.max(1)
                strong=cross&(hits==top[:,None])
                def score(z):return (z[ix,truth]/np.maximum(1,z.sum(1))).mean()
                yield dict(seed=seed,N=n,cells=c,overlap=ov,kept=k,drop=d,q=q,trial_count=trials,
                 survival=alive.mean(),correct_on=cross[ix,truth].mean(),multiple=(cross.sum(1)>1).mean(),
                 silent=(top<t).mean(),uniform=score(cross),first=score(winners),strongest=score(strong))
if __name__=='__main__':
    rows=[]
    for seed in range(100,110):
        for n in [20,80]:
            for ov in [.6,.9,1.]:rows.extend(sample(seed,n,8,ov))
    pd.DataFrame(rows).to_csv(Path(__file__).with_name('delay.csv'),index=False)
