import numpy as np,pandas as pd
from pathlib import Path
names='G0 G1 G2 G3 G3s G4 G5 G4G3 G5G3'.split()
cols='seed type rev arm valid marked align fire states mix pred best A AB B wA wB changed altered remain cap limited active delta lost'.split()
x=pd.concat([pd.read_csv(f,names=cols) for f in sorted(Path('confirm').glob('*.csv'))],ignore_index=True)
assert len(x)==1152 and not x.duplicated(cols[:4]).any() and not x.isna().any().any()
for s in range(24000,24032):
 root=Path('confirm')/str(s)
 d=x[x.seed==s].set_index(['type','rev','arm'])
 assert len(d)==36
 masks=[list(map(int,l.split())) for l in open(root.with_suffix('.masks'))]
 assert len(masks)==6
 logs=list(open(root.with_suffix('.writes')))
 assert len(logs)==72
 for j,line in enumerate(logs):
  f,*steps=line.split('|');t,r,k,b=map(int,f.split());assert len(steps)==128
  w=[int(q) for step in steps for q in step.split()]
  row=d.loc[t,r,k]
  assert len(w)==row['wB' if b else 'wA']
  if k in [1,3,4,7,8]:
   mask=masks[(3 if t else 0)+{1:0,3:1,4:2,7:1,8:1}[k]]
   assert len(set(mask[1:]))==row.marked and mask[0]==t and not set(mask[1:]).intersection(w)
  if b==0:a={q for q in set(w) if w.count(q)%2}
  else:
   y={q for q in set(w) if w.count(q)%2}
   assert len(a)==row.altered and len(y)==row.changed and len(a-y)==row.remain
 z=list(open(root.with_suffix('.probes')));assert len(z)==36
 for l in z:
  t,r,k,*p=map(int,l.split());assert len(p)==256 and max(p)==d.loc[t,r,k].best
g=x.groupby(cols[:3])
assert (g.wB.transform('min')==x.cap).all()
for k in [[0,1,2,3,4],[5,7],[6,8]]:
 assert x[x.arm.isin(k)].groupby(cols[:3])[['align','fire','states','mix','pred']].nunique().max().max()==1
x['loss']=(x.A&~x.AB).map(int.bit_count)*25
x['drift']=np.where(x.delta<0,np.nan,x.delta*100/64)
x['damage']=np.where(x.delta<0,np.nan,x.lost*100/64)
x['firing']=100*x.fire/(8*22*512)
x['Jcap']=x.limited.map(int.bit_count)*12.5
x['SAT']=x.best.eq(8).astype(int)
x['model']=x.arm.map(dict(enumerate(names)))
for c in ['A','AB','B']:x[c]=x[c].map(int.bit_count)*25
x['J']=(x.AB+x.B)/2
x['perfect']=x.J.eq(100).astype(int)
x.to_csv('derived.csv',index=False)
M='A AB B J Jcap loss wA wB changed altered remain align firing states mix best drift damage'.split()
a=x.groupby('arm')
out=a[M].mean().join(a[['perfect','SAT']].sum());out.index=names
print(out.round(3).to_string());out.to_csv('summary.csv')
print('min active, excluded arms, mean cap, zero cap conditions:',x.active.min(),x.drift.isna().sum(),x.cap.mean(),sum(x.cap==0)//9)
ds=[]
for metric in M:
 b=x.groupby(['seed','arm'])[metric].mean().unstack()
 for i,j in [(1,0),(2,1),(3,4),(5,6),(7,8),(2,0),(3,1),(5,0),(6,0),(-1,0)]:
  v=b[i]-b[j] if i>=0 else (b[7]-b[8])-(b[5]-b[6]);m=v.mean();h=2.80*v.sem()
  ds.append([metric,names[i]+'-'+names[j] if i>=0 else 'interaction',m,m-h,m+h])
d=pd.DataFrame(ds,columns=['metric','contrast','change','lo','hi']);d.to_csv('contrasts.csv',index=False)
print(d[(d.metric=='J')|((d.contrast=='G4-G5')&(d.metric.isin(['AB','B','align','drift','firing','damage'])))].round(4).to_string(index=False))
print(x.groupby(['type','arm'])[['J','drift','firing']].mean().round(3))
