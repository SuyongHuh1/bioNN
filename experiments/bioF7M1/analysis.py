import csv,glob,statistics as st,collections,math
A={};B={};skip=set()
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  if r[0]=='SKIP':skip.add(tuple(map(int,r[1:])));continue
  tag,s,t,v,g,h,*x=r;k=int(s),int(t),int(v)
  m=A if tag=='A' else B
  key=k,g,int(h)
  assert key not in m
  m[key]=tuple(map(int,x))
K=[(s,t,v) for s in range(90000,90032) for t in (0,5) if (s,t) not in skip for v in range(2)]
T=(128,1024,4096)
assert set(A)=={(k,g,h) for k in K for g in 'IR' for h in T}
L=[k for k in K if A[k,'I',4096][0]==15]
assert set(B)=={(k,g,h) for k in L for g in 'IP' for h in (0,*T)}
for k in L:
 assert B[k,'I',0]==B[k,'P',0] and B[k,'I',0][0]==15
 for g in 'IP':
  last=0
  for h in T:
   a,b,w,j,c,n=B[k,g,h]
   assert (j or a==15) and (not last or last==j) and j<=n<=h and (n==h or b==15)
   last=j
Q=[k for k in L if B[k,'I',0][1]!=15]
print('skip',skip,'all',len(K),'A4',len(L),'eligible',len(Q))
pct=lambda x:25*x.bit_count()
def band(label,keys,fn,cut=0):
 by=collections.defaultdict(list)
 for k in keys:by[k[0]].append(fn(k))
 d=[st.mean(v) for v in by.values()]
 if len(d)<2:print(label,'desc',len(d));return
 m=st.mean(d);h=3.5*st.stdev(d)/math.sqrt(len(d));nz=sum(x!=0 for x in d)
 print(label,len(d),nz,*[round(x,5) for x in (m,m-h,m+h)],'desc' if len(d)<16 or nz<8 else '+' if m-h>cut else '-' if m+h<cut else '?')
print('A arm step pct perfect constant writes')
for g in 'IR':
 for h in T:
  m,w,n=zip(*(A[k,g,h] for k in K))
  assert all(j==h or x==15 for x,j in zip(m,n))
  print(g,h,st.mean(map(pct,m)),m.count(15),sum(i in (6,9) for i in m),round(st.mean(w),3))
band('H1 pct',K,lambda k:pct(A[k,'I',4096][0])-pct(A[k,'I',128][0]))
band('H1 all',K,lambda k:100*((A[k,'I',4096][0]==15)-(A[k,'I',128][0]==15)))
band('H2 lost',Q,lambda k:100*(B[k,'I',4096][0]!=15),50)
band('H2 gain',Q,lambda k:pct(B[k,'I',4096][1])-pct(B[k,'I',0][1]))
for i in [0,1]:band('H3 '+'AB'[i],Q,lambda k:pct(B[k,'P',4096][i])-pct(B[k,'I',4096][i]),-5*i)
print('group n arm step A B A4 B4 both4 continuous4 writes blocks')
for name,keys in [('master',L),('main',Q),('early',[k for k in Q if A[k,'I',128][0]==15]),('late',[k for k in Q if A[k,'I',128][0]!=15])]:
 if not keys:continue
 for g in 'IP':
  for h in (0,*T):
   a,b,w,j,c,n=zip(*(B[k,g,h] for k in keys))
   print(name,len(keys),g,h,round(st.mean(map(pct,a)),4),round(st.mean(map(pct,b)),4),a.count(15),b.count(15),sum(x==y==15 for x,y in zip(a,b)),j.count(0),round(st.mean(w),2),round(st.mean(c),2))
for g in 'IP':
 print('total both4',g,sum(B[k,g,4096][:2]==(15,15) for k in L),'/',len(K))
