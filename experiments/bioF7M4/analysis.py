import csv,glob,statistics as st,math,collections
D={};skip=set()
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  if r[0]=='SKIP':skip.add(tuple(map(int,r[1:])));continue
  s,t,v,g,h,*z=r;k=(int(s),int(t),int(v))
  key=k,g,int(h)
  assert key not in D
  D[key]=tuple(map(int,z))
K=[(s,t,v) for s in range(93000,93032) for t in [0,5] if (s,t) not in skip for v in [0,1]]
arms=['A','B','AB','BA','X'];T=[0,128,1024,4096]
assert set(D)=={(k,g,h) for k in K for g in arms for h in T}
for k in K:
 s,t,v=k
 for h in T:
  assert D[k,'B',h][1:]==D[(s,t,1-v),'B',h][1:]
  assert D[k,'B',h][0]^D[(s,t,1-v),'B',h][0]==15
 for g in arms:
  assert D[k,g,0]==(D[k,g[0],4096] if len(g)==2 else D[k,'A',0])
  for h in T:
   a,b,w,y,i,j=D[k,g,h]
   assert 0<=a<=15 and 0<=b<=15 and i%4==j%4==0
   if g=='X':assert i==j and (i==h or a==b==15)
   elif g[-1]=='A':assert i==h or a==15
   else:assert j==h or b==15
   if g=='A':assert j==y==0
   if g=='B':assert i==w==0
def vals(k,g,h=4096):
 a,b,w,y,i,j=D[k,g,h]
 return (25*a.bit_count(),25*b.bit_count(),12.5*(a.bit_count()+b.bit_count()),a==15,b==15,a==b==15,w,y,i,j)
def ok(k,g):return vals(k,g)[5]
def single(k):return vals(k,'A')[3] and vals(k,'B')[4]
def avg(x):return round(st.mean(x),5)
print('all',len(K),'skip',sorted(skip))
print('arm budget A B J A4 B4 both writesA writesB seenA seenB')
for g in arms:
 for h in T:
  z=list(zip(*(vals(k,g,h) for k in K)))
  print(g,h,*[sum(x) if j in [3,4,5] else avg(x) for j,x in enumerate(z)])
with open('byseed.csv','x') as f:
 out=csv.writer(f);out.writerow(['contrast','metric','seed','diff'])
 for g in ['AB','BA']:
  for j in [5,2]:
   z=collections.defaultdict(list)
   for k in K:z[k[0]].append((vals(k,'X')[j]-vals(k,g)[j])*(100 if j==5 else 1))
   d=list(map(st.mean,z.values()))
   for s,x in z.items():out.writerow([g,j,s,st.mean(x)])
   n=len(d);nz=sum(i!=0 for i in d);m=st.mean(d);e=3.5*st.stdev(d)/math.sqrt(n)
   print('X-'+g,j,n,nz,*[round(v,5) for v in (m,m-e,m+e)],'desc' if n<16 or nz<8 else '+' if m>e else '-' if m< -e else '?')
  j=3 if g=='AB' else 4
  sub=[k for k in K if vals(k,g[0])[j]]
  print('retained',g,len(sub),sum(vals(k,g)[j] for k in sub),'Xonly',sum(ok(k,'X') and not ok(k,g) for k in K),'seqonly',sum(ok(k,g) and not ok(k,'X') for k in K))
print('group n A4solo B4solo bothSolo AB8 BA8 X8 J_AB J_BA J_X')
for name,sub in [('all',K),('solo',[k for k in K if single(k)]),('T0',[k for k in K if k[1]==0]),('T5',[k for k in K if k[1]==5]),('same',[k for k in K if k[0]%2==k[2]]),('opp',[k for k in K if k[0]%2!=k[2]])]:
 if sub:print(name,len(sub),sum(vals(k,'A')[3] for k in sub),sum(vals(k,'B')[4] for k in sub),sum(single(k) for k in sub),*[sum(ok(k,g) for k in sub) for g in arms[2:]],*[avg(vals(k,g)[2] for k in sub) for g in arms[2:]])
with open('cases.csv','x') as f:
 out=csv.writer(f);out.writerow(['seed','type','rev','soloA','soloB','ABa','ABb','BAa','BAb','Xa','Xb'])
 for k in K:out.writerow([*k,D[k,'A',4096][0],D[k,'B',4096][1],*[m for g in arms[2:] for m in D[k,g,4096][:2]]])
