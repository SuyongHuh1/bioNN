# Post hoc representational bounds, never applied to training.
import pandas as pd
from collections import defaultdict
from pathlib import Path
d=defaultdict(list)
for f in sorted(Path('confirm').glob('*.frames')):
 for l in open(f):
  t,r,k,i,m,*rest=l.split();d[int(f.stem),int(t),int(r),k].append(int(m))
x=pd.read_csv('stages.csv')
res=[]
for row in x.itertuples():
 s,t,r,k=row.seed,row.type,row.rev,row.phase
 scores=d[s,t,r,k]
 goal=(9 if r else 6)+16*(9 if s%2 else 6)
 def acc(u,neg):
  pred=sum((int(m>u)^neg)<<j for j,m in enumerate(scores))
  return 12.5*(8-(goal^pred).bit_count())
 assert acc(0,0)==row.J
 fixed=max(acc(u,0) for u in range(-66,65,2))
 both=max(fixed,max(acc(u,1) for u in range(-66,65,2)))
 assert row.J<=fixed<=both<=row.score
 res.append([fixed,both])
x[['threshold','either']]=res
print(x.groupby('phase')[['J','threshold','either','score','counts','raster']].mean().round(3))
print('perfect possible counts')
print((x[['J','threshold','either','score','counts','raster']]==100).groupby(x.phase).sum())
e=pd.read_csv('stability.csv')
print('eligible, final same')
print(e[(e.eligible==1)&(e.final==1)].to_string(index=False))
print('all A perfect, final simultaneous hits',sum((e.A==4)&(e.AB==4)&(e.B==4)))
print('overall AB B',e.AB.mean()*25,e.B.mean()*25)
