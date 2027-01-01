from collections import defaultdict
import csv,sys
from statistics import mean
d=defaultdict(list)
for row in csv.DictReader(open(sys.argv[1])):
    key=tuple(row[k] for k in 'mode leak alpha weak loss kind'.split())
    d[key].append([int(row[k])/v for k,v in zip('pair clear four clean recovered immediate lastonly gap'.split(),[1,1,1,1,12,12,12,4])])
print('mode leak alpha weak loss pair clear first4 branch12 branchRec cycle12 recovered immediate lastonly gap')
for k in sorted(d):
    if k[-1]=='1':continue
    a,b=[[round(100*mean(x),2) for x in zip(*d[k[:-1]+(i,)])] for i in '01']
    print(*k[:-1],*b[:5],*a[3:])
