import csv,statistics as st
from collections import defaultdict
def read(f):
 out=defaultdict(dict)
 for r in csv.reader(open(f+'.csv')):
    p=r[1]+r[2];r[1]='0';a=list(map(int,r));assert a[0] not in out[p]
    out[p][a[0]]=a
 return out
def mean(x):return '%.2f'%st.mean(x)
def ci(x):return '%.2f±%.2f'%(st.mean(x),1.96*st.stdev(x)/len(x)**.5)
def show(d,fn):
 for k,g in d.items():
    print(k,*[mean(x) for x in zip(*(fn(a) for a in g.values()))])
bits=int.bit_count
N=lambda a:100*bits(a[15])/24
R=lambda a:100*bits(a[32])/21
d=read('main')
assert len(d)==16 and all(set(g)==set(range(30601,30851)) for g in d.values())
print('role, N10 N20 N30 N40 counts, flips, event, carry, novel, final, chain')
show(d,lambda a:[*[bits(a[j]) for j in (4,6,8,10)],a[11],100*a[13]/96,100*a[14]/72,N(a),100*a[16]/8,100*a[17]/8])
print('role, P7 P21 P42 counts, flips, second lap flips, event, relation, final, full, first7, last7, first7@7 first7@21')
show(d,lambda a:[*[bits(a[j]) for j in (18,21,27)],a[28],a[28]-a[22],100*a[29]/126,100*a[30]/21,100*a[31]/21,R(a),100*bits(a[32]&127)/7,100*bits(a[32]>>14)/7,100*bits(a[20])/7,100*bits(a[26]&127)/7])
print('Hamming 0 vs 48: N, P, N vs P at 24, lap1 vs 2, N30 vs 40')
for p in 'BCDEF':
 print(p,*[mean([bits(d[p+u][i][j]^d[p+v][i][k]) for i in d[p+u]]) for u,v,j,k in [('0','48',10,10),('0','48',27,27),('24','24',10,27),('24','24',21,27),('24','24',8,10)]])
print('pp vs A novel full vs B novel full')
for p in 'CDEF':
 print(p,*[ci([f(a)-f(d[b+'24'][i]) for i,a in d[p+'24'].items()]) for b in 'AB' for f in [N,R]])
