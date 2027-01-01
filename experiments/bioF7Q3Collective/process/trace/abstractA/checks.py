import csv,statistics as s
from collections import defaultdict
d=defaultdict(dict)
for row in csv.reader(open('check.csv')):
 i,k,m,mask,f,a,n,*err=map(int,row)
 assert n==((mask&7)==7)
 d[k,m][i]=[mask.bit_count()/12,f/4,a/4,n]+[(mask>>j)&1 for j in range(12)]+[e==j for e in err for j in range(5)]
print('kind mode novel final all nine | by input (9 18 36 11 22 44 13 26 52 15 30 60) | first error 0..3 or correct for 9,18,36')
for key,v in sorted(d.items()):
 assert set(v)==set(range(25501,26001))
 print(*key,*['%.2f'%(s.mean(x)*100) for x in zip(*v.values())])
