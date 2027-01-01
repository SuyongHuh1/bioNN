import csv,statistics as s,math
from collections import defaultdict
data=defaultdict(dict)
for row in csv.reader(open('raw.csv')):
 i,k,l,r,n,*v=map(int,row)
 den=[12 if k<3 else 112,10000,12,4,4,1,12,48] if k<6 else [56,28,28,28,28,28,1,1]
 assert i not in data[k,l,r] and all(0<=a<=b for a,b in zip(v,den)) and v[4]<=v[3]
 data[k,l,r][i]=[n]+[a*100/b for a,b in zip(v,den)]
assert len(data)==72
def diff(a,b):
 x=[a[i]-b[i] for i in a]
 return '%.2f±%.2f'%(s.mean(x),1.96*s.stdev(x)/math.sqrt(len(x)))
def col(k,l,r,j):return {i:v[j] for i,v in data[k,l,r].items()}
print('kind loss random live event relation novel final exact nine/table reset digits')
for (k,l,r),d in sorted(data.items()):
 assert set(d)==set(range(25001,25501))
 if r:assert col(k,l,r,0)==col(k,l,0,0)
 print(k,l,r,*['%.2f'%s.mean(x) for x in zip(*d.values())])
print('kind loss | novel - unpruned | novel - random | novel - no trace or independent contexts | novel - scrambled or pooled table')
for k in (0,1,3,4,6):
 for l in (0,25,50,75,90):
    v=col(k,l,0,3)
    print(k,l,*[diff(v,x) for x in (col(k,0,0,3),col(k,l,int(l>0),3),col(k,l,0,7) if k<6 else col(7,l,0,3),col(k//3*3+2,l,0,3) if k<6 else col(k,l,0,6))])
