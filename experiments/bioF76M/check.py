"""Independent reconstruction of P-U estimates and intervals."""
from collections import defaultdict
from statistics import mean,stdev
from glob import glob
from gzip import open as gz
from math import exp,sqrt
pool=defaultdict(list)
for path in sorted(glob('seeds-*.csv.gz')):
    for line in gz(path,'rt'):
        arm,*a=line.strip().split(',')
        if arm=='B': seed,typ,rev,base=map(int,a)
        if arm=='R': order=list(map(int,a[2]))
        if arm=='E':
            t=int(a[0])
            d={k:[] for k in ['P','U']}
        if arm not in ('P','U'): continue
        i,score,x,m=a[:4]
        j=order[t+int(i)]
        positive=bool(seed%2) != (j in (1,2))
        raw=1-exp(-float(x)/16)
        d[arm].append((raw,raw*((int(score)>0)!=positive)))
        if i=='16':
            final=int(m)
            keep=(final&base&15)==(base&15)
            gain=bin(final//16).count('1')>bin(base//16).count('1')
            y=[sum(z) for z in zip(*d[arm])]+[bin(final).count('1')/8,int(keep and gain)]
            if arm=='P': ref=y
            else:pool[seed].append([a-b for a,b in zip(ref,y)])
v=[[mean(x) for x in zip(*group)] for group in pool.values()]
for name,col in zip(['V','W','J','K'],zip(*v)):
    m=mean(col);h=3.2*stdev(col)/sqrt(len(col))
    line=next(line for line in open('summary.txt') if line.startswith(name+' '))
    assert max(abs(float(x)-y) for x,y in zip(line.split()[4:7],[m,m-h,m+h]))<5.1e-8
    print(name,m,m-h,m+h)
