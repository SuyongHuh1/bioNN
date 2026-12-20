import pandas as pd,numpy as np
a,b,c=[pd.concat([pd.read_csv(f'{p}{i}.csv') for i in range(8)]) for p in ['truth','group','fit']]
assert (len(a),len(b),len(c))==(13440,67200,33600)
assert (c.train==c.late).all()
print('layer effects');print(a.groupby('layer')[['plus','minus','changed']].mean()/36)
print(a[['plus','minus','changed']].mean()/36)
s=a.groupby(['seed','target']).agg({'plus':'sum','base':'first'})
print('has plus', (s.plus>0).sum(),len(s),s.groupby('base').plus.agg(['size','mean']))
assert (b.groupby(['seed','target']).helpful.first()==s.plus).all()
b=b[b.helpful>0]
z=b.groupby(['budget','k','control'])
d=z[['best','random']].mean()
d['prec']=z.tp.sum()/z.positive.sum()
d['recall']=z.tp.sum()/z.helpful.sum()
d['pure']=z.pure.sum()/z.improved.sum()
print(d.round(4).to_string());d.to_csv('attribution.csv')
c['success']=c.late==4
def ci(u):
 v=u.values
 return np.round([v.mean(),*np.quantile(np.random.default_rng(218).choice(v,(5000,len(v))).mean(1),[.025,.975])],5)
for key,v in [('checks',c[c.attempts==256]),('contacts',c[c.attempts*c.k==256])]:
 m=v.groupby(['k','mode'])[['success','late','used','accepted']].mean()
 print(key,m.round(4).to_string());m.to_csv(key+'.csv')
 x=v.groupby(['seed','k','mode']).success.mean().unstack([1,2])
 for k in [1,4,16]:
  print(k,'ties vs strict',ci(x[k,1]-x[k,0]),'vs walk',ci(x[k,1]-x[k,3]),'vs single',ci(x[k,1]-x[1,1]))
for k in [2,4,8,16,48]:
 v=b[(b.k==k)&(b.budget==144)].groupby(['seed','control']).best.mean().unstack()
 print('best vs shuffled',k,ci(v[0]-v[1]))
e=pd.concat([pd.read_csv(f'extra{i}.csv') for i in range(8)]).query('attempts==256').copy()
assert len(e)==11760 and (e.train==e.late).all()
e['success']=e.late==4
print(e.groupby('mode')[['success','late','used','accepted']].mean())
x=e.groupby(['seed','mode']).success.mean().unstack()
for j in [0,2,3,4,5,6]:print('nonworse vs',j,ci(x[1]-x[j]))
print('one cue ties',ci(x[5]-x[2]))
r=pd.concat([pd.read_csv(f'serial{i}.csv') for i in range(8)])
assert len(r)==8400 and (r.final==r.late).all() and not r[r.n==4].loss.any()
r['success']=r.late==4
print(r.groupby(['n','attempts'])[['ever','success','late','loss','accepted']].mean().to_string())
v=r[r.n*r.attempts==1024].groupby(['seed','n']).success.mean().unstack()
print('4vs1',ci(v[4]-v[1]))
