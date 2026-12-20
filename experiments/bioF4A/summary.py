import pandas as pd,numpy as np
def read(k):return pd.concat([pd.read_csv(k+str(i)+'.csv') for i in range(8)],ignore_index=True)
def ci(x):
 x=np.asarray(x);print(np.round([x.mean(),*np.quantile(np.random.default_rng(57).choice(x,(5000,len(x))).mean(1),[.025,.975])],6))
a,c,r=map(read,['path','context','reuse'])
assert len(c)==512*32 and len(r)==512*72
a=a.merge(a.query('kind==1')[['seed','trial']],on=['seed','trial'])
for k in ['raw2','raw3','robust3','strict3']:a[k+'yes']=a[k]>0
print(a.groupby('kind').mean().T)
print(a.groupby(['kind','seed']).max().gt(0).groupby('kind').sum().T)
for k in ['raw2yes','raw3yes','robust3yes','strict3yes','reverse']:
 v=a.groupby(['seed','kind'])[k].mean().unstack();print(k);ci(v[0]-v[1])
c['ok']=c.sim>0
c['both']=c.groupby(['seed','gap','mode','rev']).ok.transform('min')
c['identical']=c.groupby(['seed','gap','mode','rev']).sim.transform('sum').abs()<1e-8
print(c.groupby(['gap','mode']).mean().round(5).to_string())
for g in [0,8]:
 for k in ['sim','win','acc','both']:
  v=c[c.gap==g].groupby(['seed','mode'])[k].mean().unstack();print(g,k,'vs shuffle');ci(v[3]-v[2])
r['novel']=r.cue>=2
print(r.groupby(['mode','cut','novel']).mean().round(5).to_string())
for k in ['sim','win','acc']:
 v=r[r.novel].groupby(['seed','mode','cut'])[k].mean().unstack([1,2])
 for label,ctrl in [('single',(v[0,0]+v[1,0])/2),('alt',v[3,0]),('cut',v[2,1]),('random',v[2,2])]:
  print(k,label);ci(v[2,0]-ctrl)
 print('matched vs direct');ci(v[2,2]-v[2,1])
