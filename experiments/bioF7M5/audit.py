import csv,glob,math,collections
V={};count=0
for f in glob.glob('raw/*.csv'):
 for r in csv.reader(open(f)):
  s,t,v,g,h=map(int,r[:5])
  if h<4096:continue
  V[s,t,v,100 if h==8192 else g]=sum(bin(int(m)).count('1') for m in r[5:7])==8
assert len(V)==640
for r in list(csv.reader(open('cases.csv')))[1:]:
 s,t,v,*z=map(int,r);count+=1
 assert z==[V[s,t,v,g] for g in (0,10,1,11,100)]
assert count==128
P=[]
for r in list(csv.reader(open('pairs.csv')))[1:]:
 s,u=map(int,r[:2]);assert abs(s-u)==2
 vals=[0]*4
 for t in [0,5]:
  for v in [0,1]:
   vals[0]+=2*(V[s,t,v,0]-V[u,t,v,0])*(V[s,t,v,11]-V[u,t,v,11])
   for seed in (s,u):
    a,b,c,d,e=[V[seed,t,v,g] for g in (0,10,1,11,100)]
    vals[1]+=(a-d)*(c-b)
    vals[2]+=e-a;vals[3]+=e-(a or d)
 x=[100*i/8 for i in vals]
 assert x==list(map(float,r[-4:]))
 P.append(x)
assert len(P)==16
for r in open('summary.txt'):
 if not r.startswith('H'):continue
 label,n,nz,m,lo,hi,flag=r.split()
 y=[p[int(label[1])-1] for p in P]
 mu=sum(y)/16;h=3.5*math.sqrt(sum((a-mu)**2 for a in y)/240)
 assert sum(a!=0 for a in y)==int(nz)
 assert max(abs(float(a)-b) for a,b in zip([m,lo,hi],[mu,mu-h,mu+h]))<.00000051
print('OK',len(V),len(P))
