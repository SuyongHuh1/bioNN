from pathlib import Path
import pandas as pd,numpy as np
cols='seed type rev mode A AB B writes expected candidates groups errors zero multi first cells'.split()
x=pd.concat([pd.read_csv(f,names=cols) for f in sorted(Path('confirm').glob('*.csv'))],ignore_index=True)
keys=cols[:4]
assert len(x)==768 and not x.duplicated(keys).any() and not x.isna().any().any()
assert x.groupby(keys[:3]).A.nunique().max()==1
for seed in range(23000,23032):
 logs={}
 for line in open(f'confirm/{seed}.steps'):
  a=line.split();k=tuple(map(int,a[:3]));v=logs.setdefault(k,[]);assert len(v)==int(a[3]);v.append((int(a[4]),int(a[5]),int(a[6]),float(a[7]),len(a)-8))
 assert len(logs)==24
 for r in x[x.seed==seed].itertuples():
  w=np.array(logs[r.type,r.rev,r.mode])
  assert w.shape==(128,5) and np.allclose(w.sum(0)[1:],[r.errors,r.candidates,r.expected,r.writes])
  assert ((w[:,1]==1)&(w[:,4]==0)).sum()==r.zero and (w[:,4]>1).sum()==r.multi
  assert list(w[:,0])==[t[0] for t in logs[r.type,r.rev,0]]
for c in 'A AB B'.split():x[c]=x[c].map(int.bit_count)*25
x['J']=(x.AB+x.B)/2;x['perfect']=(x.J==100)*100
for c in ['zero','multi']:x[c+'pct']=x[c]/x.errors.replace(0,np.nan)*100
x.to_csv('runs.csv',index=False)
t=x.groupby('mode')[['A','AB','B','J','perfect','writes','expected','candidates','groups','errors','zeropct','multipct']].mean()
print(t.round(3).to_string());t.to_csv('summary.csv')
print('perfect counts',x.groupby('mode').perfect.sum().values/100)
D=[]
for col in ['J','AB','B','writes']:
 tab=x.groupby(['seed','mode'])[col].mean().unstack()
 for a,b in [(5,0),(3,2),(4,2),(2,0)]:
  d=tab[a]-tab[b];m=d.mean();h=2.7*d.sem();D.append([col,a,b,m,m-h,m+h])
d=pd.DataFrame(D,columns=['metric','a','b','diff','lo','hi']);d.to_csv('contrasts.csv',index=False);print(d.round(4).to_string(index=False))
print('exclusions',sum(x['mode'].eq(0)&x['first'].eq(-1)),sum(x['mode'].eq(0)&x['first'].ge(0)&x.cells.lt(2)))
p=pd.concat([pd.read_csv(f,names='seed type rev rep q r local AB B'.split()) for f in sorted(Path('confirm').glob('*.pairs')) if f.stat().st_size],ignore_index=True)
p['J']=(p.AB.map(int.bit_count)+p.B.map(int.bit_count))*12.5
g=p.groupby(['seed','type','rev','rep'])
assert g.size().eq(6).all() and g.local.sum().eq(2).all()
assert (p.q//8==p.r//8).eq(p.local).all()
u=p.groupby(['seed','type','rev','rep','local']).J.mean().unstack()
u['diff']=u[1]-u[0];u.to_csv('matched.csv')
v=u.groupby(level=[0,1,2]).mean();w=v.groupby(level=0).mean()
print('matched',len(p),len(u),len(v),len(w),w.mean().to_dict(),w['diff'].mean()+np.array([-1,1])*2.04*w['diff'].sem())
print('better equal worse',[(u['diff']>0).sum(),(u['diff']==0).sum(),(u['diff']<0).sum()])
