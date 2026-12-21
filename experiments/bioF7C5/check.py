import gzip,glob,statistics as st,math
from collections import defaultdict
data=defaultdict(lambda:defaultdict(list))
for path in glob.glob('seeds-*.csv.gz'):
    for line in gzip.open(path,'rt'):
        k,*args=line.strip().split(',')
        if k=='S':
            s,t,r,a,m=args;m=int(m);i=0;continue
        i+=1
        if k=='E' and args[2]=='0':m=int(args[1])
        if i==128:data[s][a].append(m)
assert len(data)==128 and all(len(v)==4 for g in data.values() for v in g.values())
count=0
for line in open('summary.txt'):
    if not line.startswith(('final ','perfect ')):continue
    metric,(a,b),mean,lo,hi,n=line.split()
    def score(m):return 25*m.bit_count() if metric=='final' else 100*int(m==15)
    x=[st.mean(map(score,g[a]))-st.mean(map(score,g[b])) for g in data.values()]
    d=st.mean(x);h=3.2*math.sqrt(sum((p-d)**2 for p in x)/(128*127))
    assert all(abs(u-float(v))<1e-10 for u,v in zip((d,d-h,d+h),(mean,lo,hi)))
    assert sum(bool(v) for v in x)==int(n)
    count+=1
assert count==28
print('Independently reconstructed paired contrasts:',count)
