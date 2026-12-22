import glob,csv,collections,statistics as st,math
A={};B={};skip=set()
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  if r[0]=='SKIP':skip.add(tuple(map(int,r[1:])));continue
  tag,s,t,v,g,h,*x=r;k=int(s),int(t),int(v)
  d,key=(A,(k,int(h))) if tag=='A' else (B,(k,int(g),int(h)))
  assert key not in d
  d[key]=tuple(map(int,x))
T=(128,1024,4096)
K=[(s,t,v) for s in range(92000,92032) for t in (0,5) for v in range(2) if (s,t) not in skip]
assert set(A)=={(k,h) for k in K for h in T}
L=[k for k in K if A[k,4096][0]==15]
assert set(B)=={(k,g,h) for k in L for g in range(4) for h in (0,*T)}
Q=[k for k in L if B[k,0,0][1]!=15]
for k in L:
 for g in range(4):
  assert B[k,g,0]==B[k,0,0] and B[k,g,0][0]==15
  old=B[k,g,0]
  for t in T:
   a,b,w,j,c,n=B[k,g,t]
   assert (j or a==15) and (not old[3] or old[3]==j) and (not c or g) and (n==t or b==15)
   assert j<=n<=t and w>=old[2] and c>=old[4]
   if old[1]==15:assert (a,b,w,j,c)==old[:5]
   old=B[k,g,t]
pct=lambda x:25*x.bit_count()
def stats(r):
 a,b,w,j,c,n=r
 return (100*(not j and b==15),100*(b==15),pct(a))
def avg(x):return round(st.mean(x),5)
print('all',len(K),'skip',sorted(skip),'A4',len(L),'eligible',len(Q))
for t in T:
 m=[A[k,t][0] for k in K];print('A',t,avg(map(pct,m)),m.count(15))
print('cap step A B A4 B4 both continuousA continuousBoth writes blocks')
for g in range(4):
 for t in (0,*T):
  a,b,w,j,c,n=zip(*(B[k,g,t] for k in Q))
  print(g,t,avg(map(pct,a)),avg(map(pct,b)),a.count(15),b.count(15),sum(x==y==15 for x,y in zip(a,b)),j.count(0),sum(y==15 and not i for y,i in zip(b,j)),avg(w),avg(c))
 print('all',g,'both continuousBoth',sum(B[k,g,4096][:2]==(15,15) for k in L),sum(stats(B[k,g,4096])[0]//100 for k in L))
with open('byseed.csv','x') as f:
 out=csv.writer(f);out.writerow(['cap','metric','seed','paths','diff'])
 for g in (1,2):
  for idx,name in enumerate(['continuousBoth','B4','A']):
   z=collections.defaultdict(list)
   for k in Q:z[k[0]].append(stats(B[k,g,4096])[idx]-stats(B[k,3,4096])[idx])
   for s,v in z.items():out.writerow([g,name,s,len(v),st.mean(v)])
   d=list(map(st.mean,z.values()));n=len(d);nz=sum(x!=0 for x in d)
   m=st.mean(d);h=3.5*st.stdev(d)/math.sqrt(n);cut=-5 if idx==2 else 0
   print('diff',g,name,n,nz,*[round(x,5) for x in (m,m-h,m+h)],'desc' if n<16 or nz<8 else '+' if m-h>cut else '-' if m+h<cut else '?')
