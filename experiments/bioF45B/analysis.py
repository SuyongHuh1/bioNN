import pandas as pd
def load(p):return pd.concat([pd.read_csv(f'{p}{i}.csv') for i in range(8)])
r=load('run');p=load('path')
assert len(r)==256*140 and len(p)==256*64 and not r.duplicated(list(r.columns[:7])).any()
p['direct']=p.hops==1;p['respond']=p['first']>=0;p['time']=p['first'].where(p.respond)
print(p.groupby(['gap','loc'])[['hops','delay','direct','respond','time']].mean())
metrics=list(r.columns[7:])
r[metrics]*=100
r['sync']=r.d>0
s=r.groupby(['gap','loc','sync','task','m'])[metrics].mean()
s.to_csv('summary.csv')
print(s.round(4).to_string())
a=r.query('gap==0 and task==1 and d==0').groupby(['seed','loc','m']).full.mean().unstack(['loc','m'])
for key in [(64,0),(0,1),(0,2),(0,3),(0,4)]:
 for v in [a[key]-50,a[key]-a[0,0]]:
  print(key,round(v.mean(),5),'+/-',round(v.sem()*2.8071,5))
print('delay matched late')
print(s.late.unstack('m'))
