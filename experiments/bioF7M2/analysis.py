import glob,csv,statistics as st,collections,math
D=collections.defaultdict(dict);skip=set()
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  if r[0]=='SKIP':skip.add(tuple(map(int,r[1:])));continue
  tag,s,t,v,g,*x=r;k=int(s),int(t),int(v)
  label=tag+g+(x.pop(0) if tag in 'AB' else '')
  assert label not in D[k]
  D[k][label]=tuple(map(int,x))
K=sorted(D)
assert set(K)=={(s,t,v) for s in range(91000,91032) for t in [0,5] for v in [0,1] if (s,t) not in skip}
L=[k for k in K if D[k]['AI4096'][0]==15]
Q=[k for k in L if D[k]['BI0'][1]!=15]
for k,x in D.items():
 assert len(x)==(20 if k in L else 3)
 if k not in L:continue
 assert x['BI0']==x['BP0']==x['BQ0']
 for g in 'IPQ':
  last=prev=0
  for t in [0,128,1024,4096]:
   a,b,w,j,c,n=x['B'+g+str(t)]
   assert (not last or last==j) and (j or a==15) and j<=n<=t and (n==t or b==15) and prev<=w
   last=j;prev=w
  prior,mixed=x['F'+g]
  assert (last or prior==b) and (g!='I' or not mixed)
  if g=='I':continue
  cap,ma,mb,split,time,total=x['W'+g]
  assert total==w and cap==min(x['BP4096'][2],x['BQ4096'][2]) and time<=n
  if cap==w:assert (ma,mb)==(a,b) and split==0
  if not cap:assert (ma,mb)==x['BI0'][:2]
 if x['FP'][1]==0:assert x['BP4096']==x['BQ4096']
pct=lambda m:25*m.bit_count()
def joint(x):return int(x[0]==x[1]==15)
def continuous(x):return int(x[3]==0 and x[1]==15)
def band(label,keys,fn,cut=0):
 d=collections.defaultdict(list)
 for k in keys:d[k[0]].append(fn(D[k]))
 z=list(map(st.mean,d.values()));n=len(z);nz=sum(i!=0 for i in z)
 if n<2:print(label,n,'desc');return
 m=st.mean(z);h=3.5*st.stdev(z)/math.sqrt(n)
 print(label,n,nz,*[round(a,5) for a in [m,m-h,m+h]],'desc' if n<16 or nz<8 else '+' if m-h>cut else '-' if m+h<cut else '?')
def avg(seq):return round(st.mean(seq),5)
print('skip',sorted(skip),'all',len(K),'A4',len(L),'eligible',len(Q))
for t in ('128','1024','4096'):
 m=[D[k]['AI'+t][0] for k in K];print('A',t,avg(map(pct,m)),m.count(15))
U=[k for k in Q if D[k]['WP'][0]>0 and not(D[k]['WP'][3] or D[k]['WQ'][3])]
print('zero',sum(not D[k]['WP'][0] for k in Q),'intact',len(U))
for name,keys in [('H1',Q),('intact',U)]:
 if not keys:continue
 for g in 'PQ':
  z=[D[k]['W'+g] for k in keys];w,a,b,split,time,total=zip(*z)
  print(name,g,'W A B split presentations both',avg(w),avg(map(pct,a)),avg(map(pct,b)),sum(split),avg(time),sum(x==y==15 for x,y in zip(a,b)))
 for j in [1,2]:
  band(name+'-'+'AB'[j-1],keys,lambda x:pct(x['WP'][j])-pct(x['WQ'][j]),0 if j==1 else -5)
band('H2',Q,lambda x:100*(continuous(x['BP4096'])-continuous(x['BQ4096'])))
print('arm step A B A4 B4 both continuousA continuousBoth writes blocked')
for g in 'IPQ':
 for t in ('0','128','1024','4096'):
  z=[D[k]['B'+g+t] for k in Q];a,b,w,j,c,n=zip(*z)
  print(g,t,avg(map(pct,a)),avg(map(pct,b)),a.count(15),b.count(15),sum(map(joint,z)),j.count(0),sum(map(continuous,z)),avg(w),avg(c))
 pre=[pct(D[k]['F'+g][0])-pct(D[k]['BI0'][1]) for k in Q]
 mix=[D[k]['F'+g][1] for k in Q]
 print(g,'prior_gain',avg(pre),'mixed total/paths',sum(mix),sum(x>0 for x in mix),'all both/continuousBoth',*[sum(fn(D[k]['B'+g+'4096']) for k in L) for fn in (joint,continuous)])
