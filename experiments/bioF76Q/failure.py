"""Post hoc paired decomposition in Qrelaxed. Zero edits versus edits without success."""
import glob,gzip,statistics as st,math
from collections import defaultdict
d=defaultdict(list)
for path in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(path,'rt'):
        tag,*a=line.strip().split(',');a=list(map(int,a))
        if tag=='S':s=a[0];events={};masks={}
        if tag=='Z':masks[a[0]]=a[1]
        if tag!='T':continue
        arm,i,r,n,e,m,b=a
        events[arm,i,r]=(n,e)
        if arm!=2 or masks[1]&(1<<i):continue
        v=[events[j,i,r] for j in range(3)]
        assert all(n>0 and (e or n==17) for n,e in v)
        d[s].append(v)
assert len(d)==497 and sum(map(len,d.values()))==2445*4
for name,func in [('zero',lambda n,e:e==0),('editedFailure',lambda n,e:e>0 and n==17),('success',lambda n,e:n<17)]:
    vals=[[st.mean(func(*v[j]) for v in l) for j in range(3)] for l in d.values()]
    print(name,'R C F',*map(st.mean,zip(*vals)))
    for j in range(2):
        a=[r[j]-r[2] for r in vals];h=3.2*st.stdev(a)/len(a)**.5
        print(['RF','CF'][j],st.mean(a),st.mean(a)-h,st.mean(a)+h)
