import csv,glob,statistics as st
from decimal import Decimal
from collections import defaultdict
from itertools import combinations
def bits(x):return {i for i in range(4) if int(x)&(1<<i)}
cnt=[0]*6;D=defaultdict(list)
for f in glob.glob('raw/*.csv'):
 for r in csv.reader(open(f)):
  if r[0]!='Q':continue
  a,b=map(bits,r[5:7]);z=list(zip(map(bits,r[23::2]),map(bits,r[24::2])))
  def good(x):return a<=x[0] and len(x[1])>len(b)
  pairs=list(combinations(range(4),2))
  values={}
  for p,(i,j) in enumerate(pairs):
   x,y=z[i],z[j];m=z[p+4]
   indicators=[good(m),good(m) and not good(x) and not good(y),a<=x[0] and a<=y[0] and not a<=m[0],bool(a-x[0]) and bool(a-y[0]) and a<=m[0],max(len(x[1]),len(y[1]))<=len(b)<len(m[1]),min(len(x[1]),len(y[1]))>len(b)>=len(m[1])]
   for t,w in enumerate(indicators):cnt[t]+=int(w)
   values[i,j]=Decimal(r[11+2*p]),100*good(m),12.5*(len(m[0])+len(m[1])-len(a)-len(b))
  splits=[]
  for j in (1,2,3):
   splits.append(tuple(x+y for x,y in zip(values[0,j],values[tuple(sorted({1,2,3}-{j}))])))
  top=max(x[0] for x in splits)
  for h in (1,2):
   delta=(st.mean(x[h] for x in splits if x[0]==top)-st.mean(x[h] for x in splits))/2
   D[h,r[1],r[2]].append(delta)
assert cnt==[70,2,17,4,3,2]
print(cnt)
for h in (1,2):
 by=defaultdict(list)
 for (l,s,v),x in D.items():
  if l==h:by[s].append(st.mean(x))
 d=list(map(st.mean,by.values()))
 line=next(i for i in open('summary.txt') if i.startswith(('U' if h==1 else 'J')+' 62 '))
 assert len(d)==62 and abs(st.mean(d)-float(line.split()[5]))<0.0000051
 print(len(d),st.mean(d))
