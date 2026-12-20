import numpy as np,pandas as pd
def load(p):return pd.concat([pd.read_csv(f'{p}{i}.csv') for i in range(8)],ignore_index=True)
s,d,h,a,x=map(load,['s','d','h','audit','impact'])
assert (len(s),len(d),len(h),len(a),len(x))==(156800,7680,141120,2592,5760)
assert s.task.nunique()==245
z=d.query('depth>4 and mode==0 and rule!=1').merge(a[a.scope==0],on=['depth','rep','task','rule'],validate='1:1')
assert (z.all_x==z.all_y).all() and (z.correct==z.right).all()
def ci(v):
 u=v.values
 return np.round([u.mean(),*np.quantile(np.random.default_rng(123).choice(u,(5000,len(u))).mean(1),[.025,.975])],5)
def show(name,v):
 v.to_csv(name+'.csv');print(name,v.round(5).to_string())
g=s.groupby(['rule','mode']);m=g[['all','correct','edits']].mean();m['accuracy']=m.correct/16;m['needRate']=g.needBoth.sum()/g.pairFix.sum();m['pairRate']=g.pairFix.sum()/g.pairs.sum();show('smallSummary',m)
v=s.groupby(['task','rule','mode'])['all'].mean().unstack([1,2])
for i,j in [((2,0),(1,0)),((2,0),(3,0)),((2,3),(2,4)),((2,3),(2,1)),((2,2),(2,1))]:print(i,j,ci(v[i]-v[j]))
show('horizonSummary',h.groupby(['span','mode'])[['all','correct','changes']].mean())
w=h.groupby(['task','span','mode'])['all'].mean().unstack([1,2])
for j in [(4,0),(1,0),(8,1),(8,2),(16,0)]:print('8,0 vs',j,ci(w[8,0]-w[j]))
show('deepSummary',d.groupby(['depth','rule','mode'])[['all','correct','edits']].mean())
print('depth means',d.groupby(['depth','rule'])['all'].mean().unstack().round(4))
a['cutOK']=a[['cut0','cut1']].max(axis=1)
show('auditSummary',a.groupby(['depth','rule','scope'])[['all','right']].mean())
print(a[(a.scope==0)&(a['all']==1)].groupby(['depth','rule'])[['all','cut0','cut1','cutOK','front']].sum())
print(x[x.depth==32].groupby('layer').changed.sum().values)
for k in [8,16,32]:
 w=a.query('depth==@k and rule==2').pivot(index='rep',columns='scope',values='all')
 print('last4 vs all',k,ci(w[1]-w[0]))
