import numpy as np,pandas as pd,glob
a=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('ao[0-9]*_*.csv'))],ignore_index=True)
assert len(a)==288
s=a[a.stall==1]
print(a.groupby('f').stall.sum())
rows=[]
for f in [8,16,32,0]:
 x=s[s.f==f] if f else s
 for m in ['local','random']:
  z=x[m+'_eval'];u=x[m+'_gain']
  rows.append([f,m,len(x),(u>0).sum(),(x[m+'_strict']>0).sum(),u.mean(),z.mean(),(z>0).sum(),(z<0).sum()])
t=pd.DataFrame(rows,columns=['f','pair','stalls','positive','both_hurt','avg_train','avg_test','generalized','hurt'])
print(t.round(4).to_string(index=False));t.to_csv('ao_summary.csv',index=False)
rng=np.random.default_rng(41)
z=s.assign(found=(s.local_gain>0).astype(int)-(s.random_gain>0).astype(int),adv=s.local_eval-s.random_eval,count=1).groupby(['depth','seed'])[['found','adv','count']].sum().to_numpy()
vals=rng.choice(z,axis=0,size=(5000,len(z))).sum(1)
for j in [0,1]:
 print(z[:,j].sum()/len(s),np.quantile(vals[:,j]/vals[:,2],[.025,.975]))
