import csv,glob,itertools,math,statistics as st,collections as C
from decimal import Decimal
pairs=list(itertools.combinations(range(4),2))
names='U J exclusive loss fix flatU safeLoss harmSafe noGainGain gainGone'.split()
H={};N={};Q=C.defaultdict(set);skips=set();rows=[];total=C.Counter();examples={}
def calc(a,b,r,one,two):
 bc=int.bit_count
 def u(m):return not(a&~m[0]) and bc(m[1])>bc(b)
 out=[]
 for (i,j),m in zip(pairs,two):
  x,y=one[i],one[j];loss=bool(a&~m[0]);gain=bc(m[1])>bc(b)
  l,h=[bool(a&~v[0]) for v in (x,y)]
  g,f=[bc(v[1])>bc(b) for v in (x,y)]
  out.append([u(m),(bc(m[0])+bc(m[1])-bc(a)-bc(b))/8,u(m) and not(u(x) or u(y)),loss,bool(m[1]>>r&1),x==y==(a,b) and u(m),not(l or h) and loss,l and h and not loss,not(g or f) and gain,g and f and not gain])
 return out
for file in sorted(glob.glob('raw/*.csv')):
 for row in csv.reader(open(file)):
  t=row[0];s=int(row[1])
  if t=='SKIP':skips.add(s);continue
  v=int(row[2]);k=s,v
  if t=='H':
   assert k not in H
   H[k]=tuple(map(int,row[3:]));continue
  if t=='N':
   assert k not in N
   N[k]=0 if row[3]=='noerror' else int(row[3])
   assert (row[3]=='noerror')==(H[k][1]==15)
   continue
  assert t=='Q' and len(row)==43
  r,c,a,b,*slots=map(int,row[3:11])
  assert H[k][:2]==(a,b) and not (b>>r&1) and c not in Q[k] and len(set(slots))==4
  Q[k].add(c)
  sc=list(map(Decimal,row[11:23]))
  assert all(0<=x<=y for x,y in zip(sc[::2],sc[1::2]))
  masks=list(zip(map(int,row[23::2]),map(int,row[24::2])))
  outcomes=calc(a,b,r,masks[:4],masks[4:])
  for p,z in enumerate(outcomes):
   for n,y in zip(names,z):
    total[n]+=y
    if y and n!='J':examples.setdefault(n,(s,v,c,pairs[p],(a,b),*[masks[i] for i in pairs[p]],masks[p+4]))
  for idx,label in enumerate(['threshold','co']):
   score=sc[idx::2]
   w=[score[i]+score[5-i] for i in range(3)]
   top=[i for i in range(3) if w[i]==max(w)]
   results=[]
   for z in zip(*outcomes):
    vals=[(z[i]+z[5-i])/2 for i in range(3)]
    base=st.mean(vals);chosen=st.mean(vals[i] for i in top)
    results.append((100*base,100*chosen,100*(chosen-base)))
   rows.append((k,label,len(top),results))
assert set(H)==set(N)=={(s,v) for s in set(range(88000,88064))-skips for v in [0,1]}
assert all(len(Q[k])==min(8,n) for k,n in N.items())
print('skip',sorted(skips),'paths',len(H),'B perfect',sum(b==15 for a,b,w in H.values()),'with cells',sum(bool(x) for x in N.values()),'cells',len(rows)//2,'pairs',len(rows)*3)
print('counts',dict(total))
for n,x in examples.items():print(n,*x)
for label in ['threshold','co']:
 print(label,'ties',dict(C.Counter(t for k,l,t,z in rows if l==label)))
 for sub in [False,True]:
  groups=C.defaultdict(list)
  for k,l,t,z in rows:
   if l==label and (not sub or t<3):groups[k].append(z)
  print('informativeOnly',sub,'paths',len(groups))
  for j,n in enumerate(names):
   seeds=C.defaultdict(list)
   for k,z in groups.items():seeds[k[0]].append([st.mean(col) for col in zip(*(a[j] for a in z))])
   if not seeds:continue
   b,h,d=[list(x) for x in zip(*[[st.mean(c) for c in zip(*g)] for g in seeds.values()])]
   count=len(d);nz=sum(abs(x)>1e-10 for x in d)
   m=st.mean(d);e=3.5*st.stdev(d)/math.sqrt(count) if count>1 else math.nan
   print(n,count,nz,*[round(x,5) for x in (st.mean(b),st.mean(h),m,m-e,m+e)],'desc' if count<32 or nz<10 else '+' if m>e else '-' if m< -e else '?')
