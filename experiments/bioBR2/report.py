import pandas as pd,numpy as np
a,b,c=[pd.concat([pd.read_csv(f'{k}{i}.csv') for i in range(8)]) for k in 'abc']
assert (len(a),len(b),len(c))==(23520,2520,3360)
assert a.query('delay>=18').groupby(['seed','target'])['first'].nunique().max()==1
assert a.query('delay>=18')['repeat'].min()==257
assert b.query('mode==0').late.sum()==0
print(a.assign(hit=a['first']>=0,cycle=a['repeat']/257).groupby('delay')[['hit','late','terminal','cycle']].mean())
u=b.groupby('mode').sum()
print(u[['wrong','immediate','late','allgood']]);print(u[['immediate','late']].div(u.wrong,axis=0))
print(c.groupby('mode')[['edits','late','correct']].mean())
def ci(d):
 x=np.random.default_rng(123).choice(d,(5000,len(d))).mean(1)
 print(d.mean(),np.quantile(x,[.025,.975]))
x=a.groupby(['seed','delay']).late.mean().unstack();ci(x[24]-x[0])
x=b.groupby(['seed','mode']).late.sum().unstack();w=b.query('mode==1').groupby('seed').wrong.sum()
ix=np.random.default_rng(123).integers(0,len(w),(5000,len(w)))
print('B paired',np.quantile((x[1]-x[2]).values[ix].sum(1)/w.values[ix].sum(1),[.025,.975]))
x=c.groupby(['seed','mode']).late.mean().unstack()
for j in [0,1,3]:ci(x[2]-x[j])
e=pd.concat([pd.read_csv(f'extra{i}.csv') for i in range(8)])
assert len(e)==50400
x=e.groupby(['seed','mode']).late.sum().unstack()
print(e.groupby('mode')[['wrong','immediate','late','allgood']].sum())
print((x>0).sum())
for i in [1,3,5]:ci((x[i]-x[i+1])/28)
print('different cases by seed-target count', (e.pivot(index=['seed','target'],columns='mode',values='late')[1]!=e.pivot(index=['seed','target'],columns='mode',values='late')[3]).sum())
cap=pd.concat([pd.read_csv(f'cap{i}.csv') for i in range(8)])
assert len(cap)==3360
print('4-edit cap',cap.groupby('mode')[['edits','late','correct']].mean())
x=cap.groupby(['seed','mode']).late.mean().unstack();ci(x[2]-x[0])
