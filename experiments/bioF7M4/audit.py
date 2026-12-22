import csv,glob,collections,math
R={}
for f in glob.glob('raw/*.csv'):
 for r in csv.reader(open(f)):
  if r[0]=='SKIP':continue
  if r[4]=='4096':R[tuple(r[:4])]=tuple(map(int,r[5:7]))
z=collections.defaultdict(list)
with open('cases.csv') as f:
 for r in list(csv.reader(f))[1:]:
  k=tuple(r[:3]);a,b,*q=map(int,r[3:])
  assert (a,b)==(R[k+('A',)][0],R[k+('B',)][1])
  for j,g in enumerate(['AB','BA','X']):
   assert tuple(q[2*j:2*j+2])==R[k+(g,)]
  count=lambda m:sum((i>>j)&1 for i in m for j in range(4))
  x=count(q[4:])
  for j,g in enumerate(['AB','BA']):
   y=count(q[2*j:2*j+2])
   z[g,'5',k[0]].append(100*((x==8)-(y==8)))
   z[g,'2',k[0]].append(12.5*(x-y))
d={}
for r in csv.DictReader(open('byseed.csv')):
 k=r['contrast'],r['metric'],r['seed']
 assert k not in d
 d[k]=sum(z[k])/len(z[k])
 assert abs(d[k]-float(r['diff']))<1e-8
assert set(d)==set(z)
for line in open('summary.txt'):
 if not line.startswith('X-'):continue
 g,j,n,nz,m,lo,hi,status=line.split()
 a=[x for (p,q,s),x in d.items() if p==g[2:] and q==j]
 assert len(a)==int(n) and sum(x!=0 for x in a)==int(nz)
 v=sum(a)/len(a);h=3.5*math.sqrt(sum((u-v)**2 for u in a)/len(a)/(len(a)-1))
 assert max(abs(float(i)-y) for i,y in zip((m,lo,hi),(v,v-h,v+h)))<.0000051
print('verified',len(R),len(d))
