import csv,collections,glob,math
d=collections.defaultdict(dict)
for file in glob.glob('raw/*.csv'):
 for r in csv.reader(open(file)):
  if r[0]=='SKIP' or r[5]!='4096':continue
  b,c,i,j=map(int,r[:4]);d[b][j,2*c+i]=int(int(r[6])+int(r[7])==30)
v=[]
for r in list(csv.reader(open('blocks.csv')))[1:]:
 g=d[int(r[0])]
 for j in [0,1]:assert [int(i) for i in r[j+1]]==[g[j,k] for k in range(4)]
 a=[0]*4
 for x in range(4):
  for y in range(4):
   a[x^y]+=25*int(g[0,x]==g[1,y])
 assert a==list(map(int,r[3:7]))
 s,c,i,n=a;h=[c-n,i-n,s-c-i+n]
 assert h==list(map(int,r[7:]))
 v.append(h)
assert len(d)==len(v)
for line in open('summary.txt'):
 if not line.startswith('H'):continue
 key,n,nz,m,lo,hi,status=line.split()
 vals=[r[int(key[1])-1] for r in v]
 mu=sum(vals)/len(v);e=3.5*math.sqrt(sum((x-mu)**2 for x in vals)/len(v)/(len(v)-1))
 assert len(vals)==int(n) and sum(x!=0 for x in vals)==int(nz)
 assert max(abs(float(x)-y) for x,y in zip((m,lo,hi),(mu,mu-e,mu+e)))<.00000051
print('OK',len(v),sum(map(len,d.values())))
