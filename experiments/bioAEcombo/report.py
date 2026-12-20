import pandas as pd,numpy as np
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
x=read('flow');a=read('ae');d=read('ad')
assert len(x)==147456 and len(a)==24576
z=a.query("init==0 and protect==0").merge(d,on=['D','r','mode'],validate='1:1')
assert len(z)==6144
for c in ['main','transfer','aright','codes','edits']:assert (z[c+'_x']==z[c+'_y']).all()
m=x.groupby(['W','mode','layer'])[['codes','bits','active','constant']].mean()
m.to_csv('flowMeans.csv');print(m.codes.unstack().round(2))
s=a.query('mode==0')
print(s.groupby(['D','init','protect'])[['initialCodes','initialPossible','codes','possible','transfer','main','aright','afterA','afterB','afterJoint']].mean().round(4).to_string())
print(a[a['mode']!=0].groupby(['mode','init','protect'])[['main','aux','joint','transfer']].mean().round(4))
print(s.groupby(['init','protect'])[['main','aright','afterRight','afterA','afterB','afterJoint']].mean().round(4))
w=read('wide');r=read('ret')
assert len(w)==3072 and len(r)==6*len(s.query('protect==0 and main==1'))
z=r.query('p==0 and budget==4096').merge(s.query('protect==0 and main==1'),on=['D','r','init'],validate='1:1')
assert (z.A==z.afterA).all() and (z.B==z.afterB).all()
print(w.groupby(['D','n','adapt'])[['before','mid','right','exact']].mean().round(4))
print(r.groupby(['init','budget','p'])[['A','B','joint']].sum())
print(r.groupby(['budget','p'])[['A','B','joint','rightA','rightB']].mean())
def ci(x):
 x=np.array(x);m=(x==1).mean();l=(x==-1).mean()
 y=np.random.default_rng(120).multinomial(len(x),[m,l,1-m-l],10000)
 return np.round([x.mean(),*np.quantile((y[:,0]-y[:,1])/len(x),[.025,.975])],5)
for D,b in s.query('protect==0').groupby('D'):
 v=b.pivot(index='r',columns='init',values='main')
 print('init effect',D,ci(v[1]-v[0]))
for k,b in r.groupby(['init','budget']):
 v=b.pivot(index=['D','r'],columns='p',values='A')
 print('retention effect',k,ci(v[1]-v[0]))
a.loc[a['mode']==0,['aux','joint']]=np.nan
a.loc[a['mode']!=0,['afterA','afterB','afterRight','afterJoint']]=np.nan
a.groupby(['D','mode','init','protect']).mean().to_csv('aeMeans.csv')
r.groupby(['init','budget','p']).mean().to_csv('retMeans.csv')
w.groupby(['D','n','adapt']).mean().to_csv('wideMeans.csv')
b=read('multi')
assert len(b)==3072
z=b.query('mode==0').merge(w.query('adapt==0 and n==32'),on=['D','r'],validate='1:1')
assert len(z)==512 and (z.right_x==z.right_y).all()
print(b.groupby(['D','mode'])[['main','aux','joint']].sum().to_string())
print(b.query('mode==0 and main==1').groupby('D')[['main','resetFront','resetBack','resetFirst']].sum())
b.loc[b['mode']<4,['aux','joint']]=np.nan
b.groupby(['D','mode']).mean().to_csv('multiMeans.csv')
for D,g in b.groupby('D'):
 v=g.pivot(index='r',columns='mode',values='main')
 q=w.query('D==@D and adapt==0').pivot(index='r',columns='n',values='exact')
 print('D',D,'width',ci(q[32]-q[4]),'vs frozen',ci(v[0]-v[1]),'short vs long',ci(v[5]-v[4]))
