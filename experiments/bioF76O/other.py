"""Post hoc net change in correct answers, in units of items per branch."""
import glob,gzip,statistics as st,collections
pool=collections.defaultdict(list)
for path in sorted(glob.glob('seeds-*.csv.gz')):
    for row in gzip.open(path,'rt'):
        k,*a=row.strip().split(',')
        if k=='B':seed=int(a[0])
        if k=='R':order=a[2]
        if k=='E':t=int(a[0])
        if k=='H':h=int(a[0]);moved=False
        if k=='D':moved |= a[0]!=a[1]
        if k=='Z':z=int(a[0])
        if k not in ('P','C') or not moved:continue
        bit=16<<int(order[t+h])
        def net(mask):return (int(a[0])&mask).bit_count()-(z&mask).bit_count()
        vals=[net(mask) for mask in (bit,240^bit,15,255)]
        assert sum(vals[:3])==vals[3]
        if k=='P':ref=vals
        else:pool[seed].append(ref+vals)
v=[list(map(st.mean,zip(*l))) for l in pool.values()]
for i,name in enumerate(['trigger','other_B','A','all']):
    d=[x[i]-x[i+4] for x in v];m=st.mean(d);h=3.2*st.stdev(d)/len(d)**.5
    print(name,'P C P-C low high',st.mean(x[i] for x in v),st.mean(x[i+4] for x in v),m,m-h,m+h)
