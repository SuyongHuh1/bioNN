import csv,statistics as st
from collections import defaultdict
ref={(s,n,'F'+w):list(map(int,r)) for s,w,a,n,*r in csv.reader(open('../capacity/raw.csv')) if a=='0' and w in ('48','96')}
d=defaultdict(dict)
count=0
for s,n,a,*r in csv.reader(open('raw.csv')):
 t=list(map(int,r))
 if (s,n,a) in ref:
    assert ref[s,n,a]==t[:6]
    count+=1
 b,y,e,l,f,m,o,allocated,used,nz,c,first,sat,skip,s0,probes,removed=t
 n=int(n);s=int(s)
 assert 0<=used<=allocated and nz<=68*allocated and (n==18)==(o==-1)
 k=d[s>=32001,n,a]
 assert s not in k
 k[s]=[100*b.bit_count()/24,100*y.bit_count()/24,100*e/(6*n),100*l/n,100*f/n,100*m.bit_count()/n,100*o if n==21 else -1,allocated,used,nz,c,100*(first==1),first,sat,skip,s0,probes,removed]
assert count==400 and len(d)==28
print('400 shared baseline rows verified')
for new in [False,True]:
 for n in [21,18]:
    print('new',new,'paths',n)
    print('arm before post event rel end complete overlap allocated used nz C first% step saturation skips skip0 probes removed')
    start=32001 if new else 30851
    for a in 'F48 F96 B48 A48 P48 Q48 T48'.split():
        g=d[new,n,a]
        assert set(g)==set(range(start,start+100))
        print(a,*['%.2f'%st.mean(x) for x in zip(*g.values())])
    for a,b in [('P48','B48'),('P48','F96'),('A48','B48'),('Q48','P48'),('T48','P48')]:
        print(a,'-',b,'post, complete',end=' ')
        for j in [1,5]:
            v=[y[j]-d[new,n,b][i][j] for i,y in d[new,n,a].items()]
            z=st.mean(v);h=1.984*st.stdev(v)/10
            print('%.2f [%.2f, %.2f]'%(z,z-h,z+h),end=' ')
        print()
