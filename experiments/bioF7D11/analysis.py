import csv,glob,statistics as st,math
from functools import reduce
from operator import and_
mean=st.mean
P={};R={};skip=set()
wires=[0,2048,-2048]
rules='D F U D1 U1'.split()
for f in sorted(glob.glob('raw/*.csv')):
 t=None
 for row in csv.reader(open(f)):
  kind,s,*r=row;s=int(s)
  if kind=='SKIP':skip.add(s);continue
  c=int(r[0])
  if kind=='P':
   _,arm,q,a,*x=r
   k=s,c,q,int(a)
   assert k not in P and x[0]==x[1] and len(x)==5
   vals=[list(map(float,v.split(':'))) for v in x]
   P[k]=None
   if min(v[1] for v in vals)>0:
    rep,again,cue,ctx,b=[100*(l/h) for score,m,l,h in vals]
    assert rep==100
    P[k]=[rep,cue,ctx,b,(cue+ctx)/2-b,cue-b,ctx-b,len({v[0]>0 for v in vals})==1]
  elif kind=='T':
   assert t is None
   _,arm,v,q,*nums=r;t=s,c,int(v),q
   n,e,z,pos=map(int,nums)
  else:
   _,v,arm,*data=r
   assert kind=='R' and t==(s,c,int(v),q) and t not in R
   a0,a,b,af,bf,wa,wb,slow,aa,ab,ba,bb,const,*sc=map(int,data[:-1])
   path=[int(i,16) for i in data[-1]]
   assert len(path)==128 and path[-1]==af and (len(q)==1 or wa+wb==e-z)
   pct=lambda x:25*x.bit_count()
   keep=pct(reduce(and_,path,a&~a0));nb=pct(bf&~b)
   R[t]=dict(J=(pct(af)+pct(bf))/2,C=(keep+nb)/2,A=pct(a),Af=pct(af),Bf=pct(bf),newA=pct(a&~a0),keep=keep,newB=nb,netB=pct(bf)-pct(b),eligible=n,writes=wa+wb,errors=e,empty=z,candidates=pos/e if e else 0,const0=100*const)
   t=None
  assert arm=='div16'
 assert t is None
S=sorted(set(range(87000,87064))-skip)
assert set(R)=={(s,c,v,q) for s in S for c in wires for v in range(2) for q in rules if c or q!='F'}
assert set(P)=={(s,c,q,i) for s in S for c in wires for q in 'DU' for i in range(4)}
print('seeds',len(S),'skip',sorted(skip),'P',len(P),'T/R',len(R))
def band(label,d):
 n=len(d);nz=sum(i!=0 for i in d)
 if n<2:print(label,n);return
 m=mean(d);h=3.5*st.stdev(d)/math.sqrt(n)
 print(label,n,nz,*[round(x,4) for x in (m,m-h,m+h)],'desc' if n<32 or nz<10 else '+' if m>h else '-' if m< -h else '?')
for q in 'DU':
 for same in (False,True):
  rows=[]
  for s in S:
   groups=[]
   for c in wires:
    x=[P[s,c,q,i] for i in range(4)]
    groups.append([r for r in x if r and (not same or r[-1])])
   rows.append(groups)
  print(q,same,'rows',sum(len(g) for h in rows for g in h))
  for j,name in enumerate('repeat cue context full partial-full cue-full context-full'.split()):
   band(name,[mean(mean(r[j] for r in g) for g in h if g) for h in rows if any(h)])
def get(s,c,q,m):
 return mean(R[s,c,v,'D' if not c and q=='F' else q][m] for v in range(2))
with open('groups.csv','x') as f:
 w=csv.writer(f);fields=list(next(iter(R.values())))
 w.writerow(['wire','rule',*fields])
 for c in wires:
  for q in rules:w.writerow([c,q,*[round(mean(get(s,c,q,m) for s in S),5) for m in fields]])
for c in wires[1:]:
 for q,r in [('D',None),('F','D'),('U','D'),('U1','D1')]:
  for m in ['J','C','keep','newB','writes']:
   def gap(s,u):return get(s,c,u,m)-get(s,0,u,m) if u else 0
   band(f'{c} {q}-{r} {m}',[gap(s,q)-gap(s,r) for s in S])
   if r:
    band(f'abs {c} {q}-{r} {m}',[get(s,c,q,m)-get(s,c,r,m) for s in S])
for q,r in [('U','D'),('U1','D1')]:
 for m in ['J','C']:band(f'abs 0 {q}-{r} {m}',[get(s,0,q,m)-get(s,0,r,m) for s in S])
