import numpy as np,pandas as pd
from bg import fn
data=pd.read_csv('raw.csv').query("mode=='one' and ticks==64")
rows=[]
for (g,t),df in data.groupby(['output','target']):
 e=np.array([fn(g,s)^t for s in range(64)])
 y=(e[:,None]>>np.arange(4))&1
 Q=np.zeros((64,64))
 for m in range(6):Q[np.arange(64),np.arange(64)^2**m]=1/6
 # Renewal kernel: acceptance after j trial evaluations or rollback.
 for L in [0,1,2,4,8]:
  K=[np.diag((1-y).mean(axis=1))]
  for j in range(max(1,L)):K.append(np.zeros_like(Q))
  for r in range(4):
   W=np.diag(y[:,r]/4)
   for j in range(1,max(1,L)+1):
    W=W@Q
    if L==0:K[j]+=W;break
    K[j]+=W*(1-y[:,r])
    W=W*y[:,r]
    if j==L:K[j]+=np.diag(W.sum(axis=1))
  assert np.allclose(sum(K).sum(axis=1),1)
  S=df.start.to_numpy()
  # backward recurrence for final committed-state distribution
  I=np.eye(64);hist=[I]
  for n in range(1,513):
   R=sum(k@hist[-j] if j<=n else np.diag(k.sum(axis=1)) for j,k in enumerate(K,1))
   hist.append(R)
   if len(hist)>len(K):hist.pop(0)
   if n not in [128,512]:continue
   assert np.allclose(R.sum(axis=1),1)
   for s,dist in zip(S,df.distance):
    d=R[s];ch=e[s]
    rows.append([g,t,s,dist,L,n,d@((e&ch)==0),1-d@np.array([int(v&~ch).bit_count() for v in e])/3,d[e==0].sum()])
a=pd.DataFrame(rows,columns=['g','target','start','distance','L','budget','fix','keep','perfect'])
a.to_csv('follow.csv',index=False)
print(a.groupby(['budget','L'])[['fix','keep','perfect']].mean().round(5))
print(a.groupby(['budget','L','distance']).perfect.mean().unstack().round(4))
