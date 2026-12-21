import csv,statistics as st
from collections import defaultdict
arms='IKCX'
data=defaultdict(list)
for s in range(33000,33256):
 rows=list(csv.reader(open(f'raw/{s}.csv')))
 assert len(rows)==16
 for j,r in enumerate(rows):
  assert r[:4]==[str(s),str(5*(j//8)),str(j//4%2),arms[j%4]]
  A,B,f,g,a,b,e,w,k,x,p,o,h,n,l=map(int,r[4:-1])
  assert r[4:6]==rows[j//4*4][4:6] and len(r[-1])==128 and int(r[-1][-1],16)==f
  assert k+x+p==w and h<=o and l<=n<=k
  pc=int.bit_count
  same=A==a
  up=pc(b)>pc(B)
  cont=same and r[-1]==format(A,'x')*128
  eligible=pc(A)>=3
  final=eligible and same and up and l>0
  data[r[3]].append(dict(J=(pc(a)+pc(b))/8,strong=final and cont,final=final,eligible=eligible,same=same,cont=cont,up=up,A=pc(a)/4,B=pc(b)/4,Jfast=(pc(f)+pc(g))/8,changed=(a,b)!=(f,g),errors=e,writes=w,kept=k,expired=x,pending=p,opportunities=o,active=h,net=n,live=l))
cols=list(data['K'][0])
with open('summary.csv','x') as out:
 w=csv.writer(out);w.writerow(['arm']+cols)
 for t in arms:w.writerow([t]+[sum(r[c] for r in data[t]) for c in cols])
with open('tests.csv','x') as out:
 w=csv.writer(out);w.writerow(['control','metric','diff_pp','low','high','positive_seeds','negative_seeds'])
 for t in 'ICX':
  for c in cols[:3]:
   d=[100*(a[c]-b[c]) for a,b in zip(data['K'],data[t])]
   v=[st.mean(d[j:j+4]) for j in range(0,1024,4)]
   m=st.mean(v);e=3*st.stdev(v)/16
   w.writerow([t,c,m,m-e,m+e,sum(i>0 for i in v),sum(i<0 for i in v)])
