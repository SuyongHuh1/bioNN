import pandas as pd
from collections import Counter
c=pd.read_csv('summary.csv').query('main')
tot=Counter()
for r in c.itertuples():
 seen=set()
 def gain(m):return max(0,m.bit_count()-4-r.B) if m%16==15 else 0
 for l in open('raw/'+r.id+'.pairs'):
  i,k,q,p,u,v,m,link,sync=map(int,l.split())
  key=tuple(sorted([q,p]))
  if key in seen:continue
  seen.add(key)
  tot[k,'total']+=1
  if gain(m)>max(gain(u),gain(v)):
   tot[k,'better']+=1
   if gain(u)==gain(v)==0:tot[k,'only']+=1
   print(r.id,k,q,p,u,v,m)
print(tot)
