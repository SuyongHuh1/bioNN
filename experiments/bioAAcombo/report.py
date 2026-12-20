import pandas as pd, numpy as np
def load(n):return pd.concat([pd.read_csv(f'{n}{i}.csv') for i in range(8)],ignore_index=True)
d,f=load('d'),load('f')
assert len(d)==960 and len(f)==6720
z=pd.read_csv('minimal.csv')
assert z.word.nunique()==len(z)==256
for row in z.itertuples(index=False):
 for p in range(8):
  a=[0,0,p&1,(p>>1)&1,p>>2]
  for i in range(row.n):
   v=row[2+4*i:6+4*i]
   a.append(int(sum(a[abs(j)]^(j<0) for j in v)>=2))
  assert a[-1]==row.word>>p&1
print(z.n.value_counts())
s=d.groupby('layer').sum()
print(s[['sensitive','changed','stableFlip']].div(s.total,axis=0).assign(precision=s.changed/s.sensitive))
f['accuracy']=f.right/f.n;f['all']=f.right==f.n;f['found']=f.ever/f.n
f['step']=np.where(f.n==32,0,f.seen)
print(f.groupby(['n','step','mode'])[['accuracy','all','found','edits','seen','errors']].mean().round(4).to_string())
r=pd.read_csv('small.csv');assert len(r)==245*32*4*3
r['accuracy']=r.correct/16
print(r.groupby(['step','mode'])[['all','accuracy','changes']].mean().round(5))
def ci(a):
 ix=np.random.default_rng(220).integers(len(a),size=(4000,len(a)))
 print(np.round([a.mean(),*np.quantile(a.values[ix].mean(1),[.025,.975])],5))
for n in [32,4,16]:
 v=f[(f.n==n)&(f.step.isin([0,2048]))].pivot(index='seed',columns='mode',values='accuracy')
 print('48',n)
 for i in [0,2,3]:ci(v[1]-v[i])
v=r[r.step==4096].groupby(['table','mode'])['all'].mean().unstack()
for i in [0,2,3]:ci(v[1]-v[i])
g=pd.read_csv('paths.csv')
assert (g['level']>=g.veto).all() and (g['level']>=g.strict).all()
print(g.mean()/65536)
p=pd.read_csv('replay.csv')
assert len(p)==245*32*15
p['accuracy']=p.correct/16
print(p.groupby(['batch','mode'])[['all','accuracy','changes']].mean().round(5))
h=pd.read_csv('double.csv')
for key in ['veto','strict','level']:
 assert (h[key]>=g[key]).all()
 print(key,h[key].mean()/65536,((h[key]-g[key]).sum()/(65536-g[key]).sum()))
mix=pd.read_csv('mix.csv')
assert (mix.query('mode==0')['all'].values==r.query('mode==0')['all'].values).all()
print(mix.groupby(['step','mode'])[['all','correct','changes']].mean())
x=mix.query('step==4096').groupby(['table','mode'])['all'].mean().unstack()
ci(x[1]-x[0]);ci(x[2]-x[0])
