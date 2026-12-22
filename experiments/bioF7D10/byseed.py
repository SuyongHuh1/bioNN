"""경로마다 두 시점이 모두 유효할 때 시드별 짝차를 내보낸다."""
import csv,statistics as st,math
from collections import defaultdict
with open('byseed.csv','w') as f:
 w=csv.writer(f)
 fields=['Draw','Dnull','Dexcess','Dslot','Dadjusted']
 w.writerow(['sample','seed','metric','paths',*fields])
 for sample in ('replay','confirm'):
  summaries={x.split()[0]:x.split()[4:7] for x in open(sample+'.txt') if len(x.split())==8}
  data=defaultdict(list)
  for r in csv.DictReader(open(sample+'.metrics.csv')):
   for name in ['act','edit']:
    if r[name+'Draw']:
     data[r['seed'],name].append([float(r[name+k]) for k in fields])
  checks=defaultdict(list)
  for (s,m),v in sorted(data.items()):
   row=[sum(t)/len(t) for t in zip(*v)]
   w.writerow([sample,s,m,len(v),*row])
   for k,u in zip(fields,row):checks[m+k].append(u)
  for k,a in checks.items():
   mu=sum(a)/len(a)
   h=3.5*math.sqrt(sum((x-mu)**2 for x in a)/(len(a)*(len(a)-1)))
   assert max(abs(x-float(y)) for x,y in zip([mu,mu-h,mu+h],summaries[k]))<1e-5
  print(sample,len(data),'OK')
