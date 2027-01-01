import csv,statistics as st,sys
from collections import defaultdict
D=defaultdict(dict)
def fmt(x):return ' '.join('%.2f'%v for v in x)
for s,o,a,*x in csv.reader(open(sys.argv[1] if len(sys.argv)>1 else 'raw.csv')):
 i=int(s)
 n,p,k,m,e,r,f,w,l,q,h,j,b,c=map(int,x)
 assert i not in D[o,a] and 0<=n<=4128 and 0<=p<=1376 and 0<=h<=q<=24 and q and 0<=m<2**24
 separate=(n-2064)*(p-688)<0
 acc=50*((h/q if n>2064 else 1-h/q)+(j if p>688 else 1-j)) if separate else 0
 if a in 'OF': assert n==0 and p==1376
 if a=='O':assert acc==100
 if a=='Z':assert l==j*24 and b==c==j
 D[o,a][i]=[100*m.bit_count()/24,100*e/6,100*r,100*f,100*w,100*(m.bit_count()>=18 and w),100*separate,acc,100*n/4128,100*p/1376,100*l/24,100*j,k]
print('order arm num event relation end walk joint split strictSelect nWrite1 pWrite1 nRead1 pRead1 updates')
for o in '012':
 for a in sorted(k for t,k in D if t==o):
    d=D[o,a];assert set(d)==set(range(32201,32301))
    print(o,a,fmt(map(st.mean,zip(*d.values()))))
 for a,b in [('R','L'),('R','S'),('R','Z'),('R','V'),('R','W')]:
    if (o,a) not in D or (o,b) not in D:continue
    delta=[v[5]-D[o,b][i][5] for i,v in D[o,a].items()]
    u=st.mean(delta);h=1.984*st.stdev(delta)/10
    print(o,a,b,'joint delta CI',fmt([u,u-h,u+h]),'wins losses',delta.count(100),delta.count(-100))
