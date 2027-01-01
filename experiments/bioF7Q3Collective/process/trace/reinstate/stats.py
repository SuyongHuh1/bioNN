import csv,statistics as st,sys
from collections import defaultdict
d=defaultdict(dict)
for row in csv.reader(open(sys.argv[1] if len(sys.argv)>1 else 'raw.csv')):
 s,m,h,k,u,a,e,p,b,r,v=map(float,row)
 i=int(v)
 assert 0<=a<=u<=42 and 0<=2*i.bit_count()<=b<=p<=42 and 0<=r<=b
 assert s not in d[m,h,k]
 d[m,h,k][s]=[100*x for x in (u/42,a/42,e,p/42,b/42,i.bit_count()/21,r/42,(i&127).bit_count()/7,(i>>14).bit_count()/7)]
def ci(x):return '%.2f±%.2f'%(st.mean(x),1.96*st.stdev(x)/len(x)**.5)
print('role shape arm used exact zNRMSE prefix one pair run first7 last7 | pair vs reset, vs true')
for m,h,k in sorted(d):
 rows=d[m,h,k]
 assert len(rows)==500 and rows.keys()==d[m,h,0].keys()
 print(int(m),int(h),int(k),*['%.2f'%st.mean(v) for v in zip(*rows.values())],*[ci([v[5]-d[m,h,j][s][5] for s,v in rows.items()]) for j in (0,7)])
