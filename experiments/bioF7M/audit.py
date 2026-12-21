import glob,csv,statistics as st
from collections import defaultdict
d=defaultdict(list)
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  A,B,a,b=map(int,r[4:8]); ok=lambda x:bin(x).count('1')
  strong=ok(A)>=3 and set(r[-1])=={hex(A)[-1]} and ok(b)>ok(B) and int(r[11])>0
  d[r[3],r[0]].append(((ok(a)+ok(b))/8,int(strong)))
tests=list(csv.DictReader(open('tests.csv')))
n=0
for t in tests:
 if t['suite']!='bio' or t['metric'] not in ('strong','J') or t['comparison'].count('-')!=1:continue
 a,b=t['comparison'].split('-');j=int(t['metric']=='strong')
 v=[sum(x[j]-y[j] for x,y in zip(d[a,str(s)],d[b,str(s)]))/4 for s in range(36000,36128)]
 m=st.mean(v);e=3.2*st.stdev(v)/128**.5
 for key,x in zip(['diff','low','high'],[m,m-e,m+e]):assert abs(float(t[key])-x)<1e-10
 n+=1
assert n==16
print(n,'primary comparisons matched')
for a in ['I','H','P','M','C','MC']:
 print(a,sum(x[1] for k,items in d.items() if k[0]==a for x in items))
