"""Independent direct pairing on compressed CSV; includes repeat-level failures."""
import statistics,math,gzip,glob
from collections import defaultdict
P=defaultdict(list);Q=defaultdict(list)
for file in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(file,'rt'):
        k,*a=line.strip().split(',');a=list(map(int,a))
        if k=='S':
            seed,typ,rev,init,learned=a[:5];cost={};start={}
        if k=='Z':start[a[0]]=a[1]
        if k!='T':continue
        arm,i,r,n=a[:4];cost[arm,i,r]=n
        if arm!=2 or not learned & (1<<i):continue
        assert not (init|start[0]|start[2])&(1<<i)
        R,C,F=[cost[j,i,r] for j in range(3)]
        P[seed].append([R-F])
        if not start[1]&(1<<i):Q[seed].append([R-F,R-C,C-F])
lines=open('summary.txt').read().splitlines()
for name,p in [('P',P),('Q',Q)]:
    ix=lines.index(f'{name} seeds {len(p)} cues {sum(map(len,p.values()))//4}')
    target=lines[ix+2].split()
    assert target[0]=='steps'
    out=[]
    for x in zip(*[list(map(statistics.mean,zip(*g))) for g in p.values()]):
        m=statistics.mean(x);h=3.2*statistics.stdev(x)/math.sqrt(len(x))
        out.extend([m,m-h,m+h])
    assert max(abs(x-float(y)) for x,y in zip(out,target[-len(out):]))<5.1e-10
    print(name,*out)
