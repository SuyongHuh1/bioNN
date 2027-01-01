import csv,statistics as st
from collections import defaultdict
d=defaultdict(dict)
for n,f in [(21,'W'),(18,'X')]:
 ref={int(r[0]):r for r in csv.reader(open('../roles/restore'+f+'.csv')) if r[1:3]==['A','24']}
 for row in csv.reader(open('raw.csv')):
    i,w,a,k,b,y,e,r,t,m=map(int,row)
    if k!=n:continue
    if w==48 and a==0:
        assert [b,y,e,r,t,m]==[int(ref[i][j]) for j in (15,36,29,30,31,32)],i
    assert i not in d[n,w,a]
    d[n,w,a][i]=[100*b.bit_count()/24,100*y.bit_count()/24,100*e/(6*k),100*r/k,100*t/k,100*m.bit_count()/k]
assert len(d)==10
print('200 shared baseline rows verified against roles A')
print('paths width arm pre post event relation end complete | post and complete delta vs shared48 (pp, approx paired 95% CI)')
for (n,w,a),x in sorted(d.items(),reverse=True):
 assert set(x)==set(range(30851,30951))
 print(n,w,a,*['%.2f'%st.mean(v) for v in zip(*x.values())],end='')
 for j in [1,5]:
    v=[y[j]-d[n,48,0][i][j] for i,y in x.items()]
    z=st.mean(v);h=1.984*st.stdev(v)/10
    print(' | %.2f [%.2f, %.2f]'%(z,z-h,z+h),end='')
 print()
