import pandas as pd,numpy as np
def load(name):return pd.concat([pd.read_csv(f'{name}{i}.csv') for i in range(8)],ignore_index=True)
a,b,c=map(load,['train','frozen','pairs'])
assert [len(a),len(b),len(c)]==[18720,17280,960]
assert (c.full==c[['baseline','min1','min2','min3','min4']].sum(axis=1)).all()
P=256*255//2
b['rate']=b.pairs/P;b['unstable']/=256
b.loc[b['mask']==0,'v']=0
b=b[b['mask'].isin([0,15])].drop_duplicates()
a['acc']=a.right/a.n;a['acq']=a.learned/a.n;a['perfect']=a.right==a.n
for d in [a,b]:d['name']=d.v.map(lambda v:['off','pos','neg','pn','np','posL','negL'][min(v,5) if v<9 else 6])
print('frozen');print(b.groupby('name')[['rate','unstable']].mean().round(5))
c['multi']=c.min2+c.min3+c.min4
assert (c.strict<=c.multi).all()
print('pair counts');print(c.groupby('v').sum().drop(columns='seed').to_string());print('seeds with examples');print((c.drop(columns='seed').set_index('v')>0).groupby(level=0).sum().to_string())
g=a.groupby(['n','store','name'])
s=g[['acc','acq','perfect','checks']].mean();s['keep']=g.kept.sum()/g.learned.sum()
s.to_csv('summary.csv');print(s.loc[32].round(4).to_string())
ix=np.random.default_rng(213).integers(240,size=(5000,240))
def ci(d):
 z=d.values;return np.round([z.mean(),*np.quantile(z[ix].mean(1),[.025,.975])],5)
for data,key in [(b,'rate')]+[(a.query('n==32 and store==@i'),'acc') for i in range(3)]:
 x=data.groupby(['seed','name'])[key].mean().unstack()
 for i,j in [('pos','off'),('neg','off'),('pos','posL'),('neg','negL'),('pn','np')]:print(key,i,j,ci(x[i]-x[j]))
print('one layer',b.groupby('v').rate.mean())
d=load('follow')
assert len(d)==240*27*2
d['acc']=d.right/d.n;d['perfect']=d.right==d.n
for n in [16,32]:
 y=d[d.n==n]
 x=y.pivot(index='seed',columns=['store','v'],values='acc')
 for i in [1,2]:
  z=x[i];single=z[[16,17,18,19]].mean(axis=1)
  print(n,i,'distributed vs single',ci(z[15]-single),'across',round(z[15].mean(),4),'within',round(single.mean(),4),'all',round(z[20].mean(),4))
 print('own vs peer dist',ci(x[1,15]-x[2,15]),'all',ci(x[1,20]-x[2,20]))
 z=x[1];a1=z[[1,2,4,8]].sub(z[0],axis=0).sum(axis=1)
 print('base',z[0].mean(),'full - sum single gains',ci(z[15]-z[0]-a1))
 print('dist vs off',ci(z[15]-z[0]))
r=d[d.n==32].groupby(['store','v'])
m=r[['acc','perfect','checks']].mean();m['retention']=r.kept.sum()/r.learned.sum();print(m.round(4).to_string());m.to_csv('summary_follow.csv')
t=load('timing')
assert len(t)==2880 and t.full.sum()==12*c.query('v==1').full.sum() and t.only4.sum()==12*c.query('v==1').min4.sum()
print('example');print(t.query('seed==16231')[['omit','example0','example1']])
u=t.groupby('omit').sum()
u['rate']=u.loss/u.full;u['rate4']=u.loss4/u.only4
print(u[['rate','rate4','newpairs']].round(5))
