import csv,numpy as np
from collections import defaultdict
G=defaultdict(lambda:defaultdict(list))
for seed in range(39000,39128):
 actual={}
 for row in csv.reader(open(f'raw/{seed}.csv')):
  if row[0]=='H':key=tuple(row[1:])
  if row[0]=='D' and row[2]!='U' and int(row[3])>=2:
   actual[key+tuple(row[1:3])]=int(row[-3])^int(row[-2])
 for row in csv.reader(open(f'traces/{seed}.csv')):
  seq=list(map(int,row[-1]))
  assert len(seq)==8 and max(seq)<=5 and actual.pop(tuple(row[:5]))==sum((v==5)<<i for i,v in enumerate(seq))
  rule=row[4];k=tuple(row[:3])
  for label,arr in [('rows',seq),('A',seq[:4]),('B',seq[4:]),('max',[max(seq)])]:
   G[rule,label][k].append(np.bincount(arr,minlength=6)/len(arr))
 assert not actual
with open('propagation.csv','x') as out:
 w=csv.writer(out);w.writerow('rule unit windows seeds zero internal early sum threshold change before after diff low high'.split())
 for (rule,label),g in sorted(G.items()):
  d=defaultdict(list)
  for k,x in g.items():d[k[0]].append(np.mean(x,axis=0))
  a=100*np.array([np.mean(x,axis=0) for x in d.values()])
  before=a[:,:2].sum(axis=1);after=a[:,2:5].sum(axis=1)
  v=before-after;m=v.mean();e=3.2*v.std(ddof=1)/len(v)**.5
  w.writerow([rule,label,sum(map(len,g.values())),len(d),*a.mean(axis=0),before.mean(),after.mean(),m,m-e,m+e])
