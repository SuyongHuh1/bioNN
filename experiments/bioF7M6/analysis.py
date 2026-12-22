import csv,glob,collections,statistics as st,math,itertools
D={};skip=set()
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  if r[0]=='SKIP':skip.add(int(r[1]));continue
  b,c,i,j=map(int,r[:4]);k=b,c,i,j,int(r[5])
  assert r[4]=='X' and k not in D
  D[k]=tuple(map(int,r[6:]))
blocks=sorted(set(range(32))-skip)
T=[0,128,1024,4096]
K=list(itertools.product(blocks,range(2),range(2),range(2)))
assert set(D)=={(*k,t) for k in K for t in T}
for b,c,i,j in K:
 prev=D[b,c,i,j,0]
 assert prev==D[b,c,i,0,0] and not any(prev[2:])
 for h in T[1:]:
  a,m,w,x,n,l=row=D[b,c,i,j,h]
  assert n==l and n%4==0 and (n==h or (n<h and a==m==15))
  assert all(u>=v for u,v in zip(row[2:],prev[2:]))
  if prev[:2]==(15,15):assert row[:4]==prev[:4]
  prev=row
def win(b,c,i,j):return int(D[b,c,i,j,4096][:2]==(15,15))
def avg(x):return round(st.mean(x),6)
print('blocks',len(blocks),'skip',sorted(skip))
for t in T:
 z=[D[*k,t] for k in K]
 print('stage',t,len(z),sum(r[:2]==(15,15) for r in z),avg(12.5*(r[0].bit_count()+r[1].bit_count()) for r in z))
for name,test in [('T0',lambda b:not b&4),('T5',lambda b:b&4),('same',lambda b:b%4 in (0,3)),('opposite',lambda b:b%4 in (1,2))]:
 y=[win(*k) for k in K if test(k[0])]
 print(name,sum(y),len(y))
names='S C I N H1 H2 H3'.split()
trans=collections.Counter();outcomes=collections.Counter();rows=[]
with open('blocks.csv','x') as f:
 out=csv.writer(f);out.writerow(['block','run0','run1',*names])
 for b in blocks:
  codes=[''.join(str(win(b,c,i,j)) for c in range(2) for i in range(2)) for j in range(2)]
  for c in range(2):
   outcomes[tuple(sum(win(b,c,i,j) for j in range(2)) for i in range(2))]+=1
   for i in range(2):trans[win(b,c,i,0),win(b,c,i,1)]+=1
  S,C,I,N=[25*sum(win(b,c,i,0)==win(b,c^dc,i^di,1) for c in range(2) for i in range(2)) for dc,di in [(0,0),(0,1),(1,0),(1,1)]]
  row=[S,C,I,N,C-N,I-N,S-C-I+N]
  rows.append(row);out.writerow([b,*codes,*row])
print('transitions',sorted(trans.items()))
print('circuit success counts',sorted(outcomes.items()))
for name,z in zip(names,zip(*rows)):
 m=st.mean(z);n=len(z);nz=sum(x!=0 for x in z)
 e=3.5*st.stdev(z)/math.sqrt(n)
 print(name,n,nz,*[round(y,6) for y in [m,m-e,m+e]],'desc' if n<24 or nz<8 or not name.startswith('H') else '+' if m>e else '-' if m< -e else '?')
