import csv,statistics as st
from collections import defaultdict
d=defaultdict(dict)
for s,m,a,k,l,n,*v in csv.reader(open('follow.csv')):
 s,m,a,n=map(int,[s,m,a,n]);v=list(map(int,v))
 if k=='C':
    assert len(v)==45
    u=v[2::3]
    y=[x*100/21 for x in [u[0],u[1],u[2],st.mean(u[3:])]]
 else:
    den=[24,72,24,8,8] if k=='N' else [36,6,6,6,90,15,15,15,7,7]
    assert len(den)==len(v)
    y=[x*100/b for x,b in zip(v,den)]+[n]
 assert s not in d[k,m,a]
 d[k,m,a][s]=y
def get(k,m,a,j):return [d[k,m,a][i][j] for i in range(28501,29001)]
def diff(x,y):return [a-b for a,b in zip(x,y)]
def ci(x):return '%.2f±%.2f'%(st.mean(x),1.96*st.stdev(x)/len(x)**.5)
for key,v in sorted(d.items()):
 assert len(v)==500
 print(key,*['%.2f'%st.mean(x) for x in zip(*v.values())])
for k,j,h in [('P',3,7),('N',0,1)]:
 def g(a,t):return get(k,-2,a,t)
 assert g(0,-1)==g(1,-1)==g(2,-1)
 x=diff(g(1,j),g(0,j));y=diff(g(1,h),g(0,h))
 print(k,ci(x),ci(y),ci(diff(x,y)),ci(diff(g(1,j),g(2,j))))
for m in [-24,-36]:
 c=lambda j:get('C',m,0,j)
 print(m,'AD-reset, AD-random, DA-random, random-reset',*[ci(diff(c(i),c(j))) for i,j in [(1,0),(1,3),(2,3),(3,0)]])
