"""Independent reconstruction of P-C estimates and intervals."""
from collections import defaultdict
from statistics import mean,stdev
from glob import glob
from gzip import open as gz
from math import exp,sqrt
pools=[defaultdict(list) for _ in range(2)]
for path in sorted(glob('seeds-*.csv.gz')):
    for line in gz(path,'rt'):
        arm,*a=line.strip().split(',')
        if arm=='B': seed,typ,rev,base=map(int,a)
        if arm=='R': order=list(map(int,a[2]))
        if arm=='E':
            t=int(a[0])
            d={k:[] for k in ['P','C']}
            exact=True;diff=False;edits=[]
        if arm=='D':exact &= a[1::2]==a[2::2]
        if arm=='P':edits.append(a[4:])
        if arm=='C':diff |= edits[int(a[0])-1]!=a[4:]
        if arm not in ('P','C'): continue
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
            else:
                delta=[a-b for a,b in zip(ref,y)]
                pools[1][seed].append(delta)
                if exact and diff:pools[0][seed].append(delta)
for index,pool in enumerate(pools):
 v=[[mean(x) for x in zip(*group)] for group in pool.values()]
 for name,col in zip(['V','W','J','K'],zip(*v)):
    m=mean(col);h=3.2*stdev(col)/sqrt(len(col))
    line=[line for line in open('summary.txt') if line.startswith(name+' ')][index]
    assert max(abs(float(x)-y) for x,y in zip(line.split()[5:8],[m,m-h,m+h]))<5.1e-8
    print(name,m,m-h,m+h)
