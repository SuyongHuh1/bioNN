import pandas as pd,numpy as np
pd.set_option('display.width',250)
d=pd.read_csv('test_all.csv');rng=np.random.default_rng(20270211)
K=['E1_ok','E6_ok','E24_ok','mix12_ok','mix24_ok','free64_ok','Sonly6_ok']
m=d[(d.mix=='noBB')&(d.d==0)&(d.env=='both')]
print('n seeds',d.seed.nunique(),'rows',len(d))
t=(m.groupby('arm',sort=False)[['sep','graph','links','move']+K+['E6_P']].mean()*100).round(2);t['full12']=m[m.E6_ok>.9999].groupby('arm').size();print(t.to_string())
def ci(x):
    b=x[rng.integers(0,len(x),(10000,len(x)))].mean(1);return np.round(100*np.array([x.mean(),*np.quantile(b,[.025,.975])]),2)
for mix in ['noBB','noAA','noBA','noAB']:
  for L in (0,1):
    q=d[(d.mix==mix)&(d.d==L)&(d.env=='both')].pivot(index='seed',columns='arm',values='E6_ok');print(mix,L,'scene',ci(q.scene.values),'diff',ci((q.scene-q.old).values),'full12',int((q.scene>.9999).sum()),int((q.old>.9999).sum()))
print((d[d.arm.isin(['old','scene','given'])].groupby(['env','arm'],sort=False)[['sep','graph']+K].mean()*100).round(1).to_string())
q=m[m.arm=='scene'];print('E6 == mix12 corr', (q.E6_ok-q.mix12_ok).abs().mean(), 'E6 ok given graph',(q.E6_ok*12).sum(),(q.graph*12).sum())
# skew per seed of full12 etc
for f in ['n0.05','n0.1','n0.2','null']:
    x=pd.read_csv(f+'.csv');print(f);print((x[x.arm.isin(['old','scene','scene.m8','given'])].groupby('arm',sort=False)[['pre','sep','graph','links']+K].mean()*100).round(1).to_string())
n=205;p=int((q.E6_ok>.9999).sum());z=1.96;N=256;ph=p/N;print(p,[(ph+z*z/2/N+s*z*((ph*(1-ph)/N+z*z/4/N/N)**.5))/(1+z*z/N) for s in(-1,1)])
