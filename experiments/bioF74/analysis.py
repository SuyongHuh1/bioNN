import csv,statistics as st,math
from collections import defaultdict
import numpy as np
groups=defaultdict(lambda:defaultdict(list))
cover=defaultdict(list)
metrics=['J','joint','loss','current','other7','A','B']
pc=int.bit_count
states=set();conditions=set()
for seed in range(34000,34256):
 rows=list(csv.reader(open(f'raw/{seed}.csv')))
 assert [(r[2],r[3]) for r in rows if r[0]=='S']==[('0','0'),('0','1'),('5','0'),('5','1')]
 for r in rows:
  if r[0]=='S':continue
  assert r[0]=='D'
  s,t,v,j,h,m,b,a,*tail=map(int,r[1:])
  key=(s,t,v);state=key+((j-1)//32,)
  assert s==seed and state not in states and 1<=j<=128 and a&(16<<h) and m>=2 and len(tail)==4*m+27
  states.add(state);conditions.add(key)
  q,levels,one,drop=map(list,zip(*[tail[i:i+4] for i in range(0,4*m,4)]))
  assert len(set(q))==m and all(0<=l<=3 for l in levels)
  def score(x):
   same=(x&15)==(b&15)
   current=(x>>(4+h))&1
   return np.array([pc(x)/8,same and pc(x>>4)>pc(b>>4),pc(x&15)<pc(b&15),current,(pc(x)-current)/7,pc(x&15)/4,pc(x>>4)/4],float)
  def avg(xs):return np.mean([score(x) for x in xs],axis=0)
  for i,name in enumerate('DNF'):
   ix=[l for l in range(m) if levels[l]>i];k=len(ix)
   cand,*u=tail[4*m+i*9:4*m+i*9+9]
   cover[name].append((m,k,k==0,k==m,0<k<m,2<=k<m))
   if not k or k==m:assert set([cand]+u)=={a if k else b}
   if k==1:assert cand==one[ix[0]]
   if k==m-1:assert cand==drop[next(l for l in range(m) if l not in ix)]
   def add(mode,x,y,z):groups[name,mode][key].append(np.stack([x,y,z]))
   add('all',score(cand),avg(u),score(b))
   if 0<k<m:
    add('single',avg([one[l] for l in ix]),avg(one),score(b))
    add('remove',score(a)-avg([drop[l] for l in ix]),score(a)-avg(drop),score(a)*0)
    if k>=2:add('group',score(cand),avg(u),score(b))
with open('coverage.csv','x') as f:
 w=csv.writer(f);w.writerow('rule states conditions candidates kept none full single group'.split())
 for name,arr in cover.items():w.writerow([name,len(states),len(conditions),*np.sum(arr,axis=0)])
with open('effects.csv','x') as f:
 w=csv.writer(f);w.writerow('rule mode metric states conditions seeds selected random baseline diff low high'.split())
 for (name,mode),g in sorted(groups.items()):
  d=defaultdict(list)
  for key,x in g.items():d[key[0]].append(np.mean(x,axis=0))
  data=100*np.array([np.mean(x,axis=0) for x in d.values()])
  diff=data[:,0]-data[:,1];err=3.1*diff.std(axis=0,ddof=1)/math.sqrt(len(d))
  for i,metric in enumerate(metrics):
   m=diff[:,i].mean()
   w.writerow([name,mode,metric,sum(map(len,g.values())),len(g),len(d),*data.mean(axis=0)[:,i],m,m-err[i],m+err[i]])
