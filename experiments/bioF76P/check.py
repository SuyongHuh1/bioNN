"""Independent replication of primary contrasts, plus exploratory initially-wrong subset."""
from collections import defaultdict
from statistics import mean, stdev
import gzip,glob,math
pool=defaultdict(lambda:defaultdict(list))
def emit(name,x,y):
    pool[name][s].append((x,y))
for f in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(f,'rt'):
        k,*v=line.strip().split(',');a=list(map(int,v))
        if k=='S':
            s,t,rev,init,A,R,F,*_=a
            targets={j for j in range(4) if A&(1<<j) and not (R|F)&(1<<j)}
            learned={j for j in targets if not init&(1<<j)}
            store={}
        if k!='T':continue
        arm,i,r,n,e,m,b=a
        if i not in targets:continue
        if arm==0:store[i,r]=(n,m)
        if arm!=1:continue
        steps,mask=store[i,r]
        emit('cue',steps,n)
        if i in learned:emit('learnedCue',steps,n)
        for j in targets-{i}:
            x,y=(mask>>j)%2,(m>>j)%2
            emit('pair',x,y)
            if i in learned and j in learned:emit('learnedPair',x,y)
assert len(glob.glob('seeds-*.csv.gz'))==32
lines=open('summary.txt').read().splitlines()
for name in ('cue','pair','learnedCue','learnedPair'):
    p=pool[name];N=len(p);units=sum(map(len,p.values()))//4
    print(name,N,units)
    if not N:continue
    dif=[mean(x-y for x,y in g) for g in p.values()]
    m=mean(dif);h=3.2*stdev(dif)/math.sqrt(N) if N>1 else math.inf
    print('R,F',*[mean(mean(col) for col in cols) for cols in zip(*(zip(*g) for g in p.values()))])
    print('diff,low,high',m,m-h,m+h)
    if name in ('cue','pair'):
        start=lines.index(f'{name} seeds {N} units {units}')
        field='steps' if name=='cue' else 'co'
        target=next(l.split()[3:] for l in lines[start:] if l.startswith(field+' '))
        assert all(abs(a-float(b))<5.1e-9 for a,b in zip([m,m-h,m+h],target))
