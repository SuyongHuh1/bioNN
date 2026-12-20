import pandas as pd,numpy as np
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
key=['seed','type','rev','mode']
e=pd.read_csv('expected.csv')
pd.testing.assert_frame_equal(e.sort_values(key).reset_index(drop=True),read('check')[e.columns].sort_values(key).reset_index(drop=True))
print('confirmed',len(e))
def ci(v,k=1.96):
 h=k*v.sem();return np.round([v.mean(),v.mean()-h,v.mean()+h],4)
def pc(v):return v.map(int.bit_count)*25
x=read('main')
assert len(x)==4096 and not x.duplicated(key+['reader']).any() and not x.isna().any().any()
assert x.groupby(['seed','type','rev','reader']).A0.nunique().max()==1
for c in ['A','AB','B']:
 x[c]=pc(x[c+'0'].where(x.reader==0,x[c+'1']))
for c in ['AB','B']:
 a,b,d=[x[c+str(j)] for j in (2,3,4)]
 assert ((a&b|b&d|a&d)==x[c+'1']).all()
 x[c+'split']=pc((a^b)|(a^d))
 x[c+'change']=pc(x[c+'0']^x[c+'1'])
 x[c+'post']=pc(x[c+'1'])-pc(x[c+'0'])
x['J']=(x.AB+x.B)/2
x['perfect']=100*(x.J==100)
x['gap']=x.A-x.AB
x['switch']=(x.ABpost+x.Bpost)/2
t=x.groupby(['reader','mode'])[['A','AB','B','J','gap','perfect','edB','used','both','distinct','obs','ABsplit','Bsplit','ABchange','Bchange','switch']].mean()
t['bothPct']=100*t.both/t.used;t['distinctPct']=100*t.distinct/t.obs
print(t.round(3).to_string());t.to_csv('summary.csv')
for col in ['J','AB','B','A','gap','edB']:
 b=x.groupby(['seed','reader','mode'])[col].mean().unstack(['reader','mode'])
 print(col)
 for name,v in [('multi',b[1].mean(axis=1)-b[0].mean(axis=1)),('ctx-protect',(b[1,2]+b[0,2]-b[1,1]-b[0,1])/2),('ctx-random',(b[1,2]+b[0,2]-b[1,3]-b[0,3])/2),('joint-base',b[1,2]-b[0,0]),('interaction',b[1,2]-b[1,1]-b[0,2]+b[0,1])]:
  print(name,ci(v,2.64 if col=='J' else 1.96))
for r in [0,1]:
 y=x[x.reader==r].groupby('seed').mean()
 print('post',r,ci(y['switch']),ci(y.ABpost),ci(y.Bpost))
print(x.groupby(['type','mode','reader']).J.mean().unstack())
p=read('probe');p['safe']=p.fix*(1-p.harm);p['no']=1.
print('probes',len(p),p.seed.nunique(),p.harm.sum(),p.safe.sum())
for outcome in ['harm','safe']:
 out={}
 for j in ['no','full','ctx','rnd']:
  def avg(col):return col.groupby(p.seed).sum()
  out[j]=100*avg(p[outcome]*p[j])/avg(p[j])
  print(outcome,j,ci(out[j]),'accept',p[j].mean())
 print('ctx minus random',ci(out['ctx']-out['rnd']))
print('split correct discordance',x.groupby('reader')[['ABsplit','Bsplit','ABchange','Bchange']].mean())
