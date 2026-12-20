"""Exploratory after baseline. Unpredicted branches vs actually offered.
Matched amount of outside activity via within-column permutation."""
import numpy as np, pandas as pd
from run import dataset,ROOT
rows=[]
for seed in range(110,130):
 for core in (0,12):
  for bias in (0,.5,.75):
   X,W,ids,labels,y,inv=dataset(seed,20,200,8,'prefix',core,bias)
   g=np.random.default_rng(seed)
   a=g.choice(1600,800,False)//40
   b=np.arange(800)
   # rows of W are first occurrences sorted by pair id
   parents=a[np.argsort(inv)]
   out=X.toarray().astype(bool)
   truth=W[inv].toarray().astype(bool)
   assert (out&truth).sum()==16000
   # Shuffle non-target cells across all 1580 other cell positions, preserving count and truth.
   r=np.random.default_rng(seed+7800)
   shuffled=truth.copy()
   for j in b:
    loc=np.flatnonzero(~truth[j])
    shuffled[j,loc]=r.permutation(out[j,loc])
   # Shuffle only within each active column and leave target cells fixed
   pos=ids[inv]
   remaining=(pos[:,:,None]//8)*8+((pos[:,:,None]+np.arange(1,8))%8)
   ctrl=truth.copy()
   ctrl[b[:,None,None],remaining]=np.take_along_axis(out[b[:,None,None],remaining],r.random(remaining.shape).argsort(2),axis=2)
   for name,z in [('intact',out),('column',ctrl),('global',shuffled)]:
    assert np.array_equal(out.sum(1),z.sum(1))
    h=(W@z.astype(np.int32).T).T
    wrong=labels[None,:]!=y[:,None]
    decoy=(h>=16)&wrong
    offered=(parents[None,:]==a[:,None])
    trace=np.where(wrong,h,-1).max(1)
    labels_on=np.stack([h[:,labels==j].max(1) for j in range(16)],axis=1)>=16
    rows.append(dict(seed=seed,common=core,bias=bias,control=name,active=z.sum(1).mean(),
      false_gate=decoy.any(1).mean(),not_offered=(decoy&~offered).any(1).mean(),
      offered=(decoy&offered).any(1).mean(),margin=(20-trace).mean(),uniform=(1/labels_on.sum(1)).mean()))
pd.DataFrame(rows).to_csv(ROOT/'stress.csv',index=False)
