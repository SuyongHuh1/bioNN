import csv,glob,statistics as st,math,collections
D={}
S=range(93000,93032)
K=[(s,t,v) for s in S for t in (0,5) for v in (0,1)]
arms=['00','10','01','11']
T=[0,128,1024,4096]
for f in sorted(glob.glob('raw/*.csv')):
 for s,t,v,g,h,*r in csv.reader(open(f)):
  key=((int(s),int(t),int(v)),g,int(h))
  assert key not in D
  D[key]=tuple(map(int,r))
assert set(D)=={(k,g,h) for k in K for g in arms for h in T+([8192] if g=='00' else [])}
for k in K:
 for g in arms:
  prev=D[k,g,0]
  assert prev==D[k,'00',0] and prev[2:]==(0,0,0,0)
  for h in T[1:]+([8192] if g=='00' else []):
   a,b,w,x,i,j=row=D[k,g,h]
   assert i==j and i%4==0 and i<=h and (i==h or a==b==15)
   assert all(m>=n for m,n in zip(row[2:],prev[2:]))
   if prev[:2]==(15,15):assert prev[:4]==row[:4]
   prev=row
for f in glob.glob('../bioF7M4/raw/*.csv'):
 for s,t,v,g,h,*r in csv.reader(open(f)):
  if g=='X':assert tuple(map(int,r))==D[(int(s),int(t),int(v)),'00',int(h)]
def win(k,g,h=4096):return int(D[k,g,h][:2]==(15,15))
def avg(x):return round(st.mean(x),6)
def other(k):return k[0]^2,k[1],k[2]
def metrics(k):
 a,b,c,d=[win(k,g) for g in arms];e=win(k,'00',8192)
 same=a==d;cross=a==win(other(k),'11')
 order=(abs(a-b)+abs(c-d))/2
 draw=(abs(a-c)+abs(b-d))/2
 return [100*x for x in [same,cross,order,draw,same-cross,order-draw,e-a,e-max(a,d)]]
print('arm limit perfect pct J meanExecutedPerTask')
for g in arms:
 for h in T[1:]+([8192] if g=='00' else []):
  rows=[D[k,g,h] for k in K];n=sum(win(k,g,h) for k in K)
  print(g,h,n,n*100/len(K),avg(12.5*(a.bit_count()+b.bit_count()) for a,b,*_ in rows),avg(r[-1] for r in rows))
with open('cases.csv','x') as f:
 out=csv.writer(f);out.writerow(['seed','type','rev',*arms,'extended'])
 rows=[]
 for k in K:
  row=[win(k,g) for g in arms]+[win(k,'00',8192)]
  out.writerow([*k,*row]);rows.append(row)
print('success count across four',sorted(collections.Counter(sum(x[:4]) for x in rows).items()))
for a in (0,1):
 z=[r for r in rows if r[0]==a]
 print('base',a,'n',len(z),'successes 10 01 11 ext',*[sum(c) for c in list(zip(*z))[1:]])
print('extension vs either',sorted(collections.Counter((r[4],max(r[0],r[3])) for r in rows).items()))
names=['same','cross','order','draw','H1','H2','H3','H4']
units={}
with open('pairs.csv','x') as f:
 out=csv.writer(f);out.writerow(['seed1','seed2',*names])
 for s in S:
  if s>(s^2):continue
  z=[metrics(k) for k in K if k[0] in (s,s^2)]
  assert len(z)==8
  units[s]=[st.mean(x) for x in zip(*z)]
  out.writerow([s,s^2,*units[s]])
for n,d in zip(names,zip(*units.values())):
 m=st.mean(d);e=3.5*st.stdev(d)/math.sqrt(len(d));nz=sum(x!=0 for x in d)
 print(n,len(d),nz,*[round(x,6) for x in [m,m-e,m+e]],'desc' if not n.startswith('H') or len(d)<16 or nz<6 else '+' if m>e else '-' if m< -e else '?')
