import numpy as np
import pandas as pd
g=np.random.default_rng(23017)
rows=[]
for noise in ('random','persistent_label','paired'):
 for p in (.05,.1,.2):
  s=np.zeros(12800,int)
  f=s.copy()
  score=[]
  for t in range(100):
   if noise!='paired' or t%2==0:
    y=(g.random(s.size)<p)*(g.integers(1,16,s.size) if noise=='random' else 1)
   s=np.where(y==f,y,s)
   f=y
   score.append((s==0).mean())
  rows.append([noise,p,np.mean(score)])
df=pd.DataFrame(rows,columns=['noise','error_rate','post_update_accuracy'])
print(df)
df.to_csv('stress.csv',index=False)
# Two already learned context templates for the same 30 keys.
# Compare use of prior templates with a new regime unrelated to the learned alternate.
out=[]
for learned in (True,False):
 for p in (0,.1,.2):
  a=g.integers(0,16,(10000,30))
  b=(a+g.integers(1,16,a.shape))%16
  world=g.integers(0,2,(len(a),1))
  alt=b if learned else (a+g.integers(1,16,a.shape))%16
  truth=np.where(world,alt,a)
  obs=truth[:,:5].copy()
  obs=np.where(g.random(obs.shape)<p,np.where(obs==a[:,:5],b[:,:5],a[:,:5]),obs)
  evidence=((obs==b[:,:5]).sum(1)>(obs==a[:,:5]).sum(1))[:,None]
  pred=np.where(evidence,b,a)
  out.append([learned,p,(pred[:,5:]==truth[:,5:]).mean(),(a[:,5:]==truth[:,5:]).mean()])
df=pd.DataFrame(out,columns=['known_alternate','flip','selected','stay_A'])
print(df)
df.to_csv('transfer.csv',index=False)
