import pandas as pd, numpy as np, glob
tasks=pd.read_csv('tasks.csv')
bs=[]
for f in sorted(glob.glob('*.raw')):
 a=pd.read_csv(f)
 assert len(a)==2016*96*2 and not a.duplicated(['id','rep','budget']).any()
 assert (a.perfect==((a.keep==3)&(a.fix==1))).all()
 a['keep']/=3
 bs.append(a.groupby(['mode','budget','id']).mean().drop(columns='rep').reset_index())
b=pd.concat(bs,ignore_index=True).join(tasks,on='id')
assert len(b)==2016*22
assert b[b['mode']=='clean'].tries.sum()==0
assert b[b['mode']=='none'].fix.sum()==0
b.to_csv('per_task.csv',index=False)
c=b.groupby(['budget','mode'])[['fix','keep','perfect','live','tries','writes']].mean()
print(c.round(5).to_string());c.to_csv('summary.csv')
d=b.groupby(['budget','mode','distance']).perfect.mean().unstack()
print(d.round(4).to_string());d.to_csv('distance.csv')
for n in (128,512):
 x=b[b.budget==n].pivot(index='id',columns='mode',values='perfect')
 for name in ['sync','infinite','independent','iid',str(n)]:
  v=x.four; y=x[name] if name in x else tasks[name]
  se=np.sqrt((v*(1-v)+(y*(1-y) if name in x else 0)).sum()/95)/len(x)
  print(n,name,'diff',round((v-y).mean(),6),'MC95 halfwidth',round(1.96*se,6))
