"""Independent S contrasts from compressed raw data, without choices.csv."""
import collections, glob, gzip, statistics as st, math
pairs=collections.defaultdict(list)
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(fn,'rt') as f:
        for line in f:
            p=line.strip().split(',')
            if p[0]=='H':
                seed=int(p[1])
                base=int(p[4])
                priority=list(map(int,p[5]))
                events=collections.Counter()
                n=0
            if p[0]!='E':continue
            r,a,b,k,c,*trace=map(int,p[1:])
            n+=1
            if all(m%16==base%16 for m in trace) and bin(trace[-1]//16).count('1')>bin(base//16).count('1'):
                events[a,b,k]+=1
                if r<4 and a==b==0:events[k]+=1
            if n==240:
                full=max(priority,key=lambda k:events[0,0,k])
                short=max(priority,key=lambda k:events[k])
                def gain(a,b):
                    return (events[a,b,full]-st.mean(events[a,b,i] for i in range(4)))/12
                pairs[seed].append([gain(1,1),(events[1,1,full]-events[1,1,short])/12,
                    gain(0,1)-gain(1,1),gain(1,0)-gain(1,1),gain(0,1)-gain(1,0)])
summary=open('summary.txt').read().split('A>= 3')[0].splitlines()
per_seed=[[st.mean(x) for x in zip(*rows)] for rows in pairs.values()]
for label,x in zip(['G11','12-4','shared_order','shared_draw','order-draw'],zip(*per_seed)):
    mu=st.mean(x)
    h=3.2*st.stdev(x)/math.sqrt(len(x))
    s=f'{label} {mu:.7f} [{mu-h:.7f}, {mu+h:.7f}]'
    assert s in summary,s
    print(s)
