"""Independent calculation using low vs high minus the random expectation."""
from collections import defaultdict
from math import sqrt
from statistics import mean,stdev
import glob,gzip
d=defaultdict(list);f=defaultdict(dict)
for path in sorted(glob.glob('seeds-*.csv.gz')):
    for row in gzip.open(path,'rt'):
        k,*v=row.strip().split(',')
        if k=='S':
            s,t,r,a,m=v;s=int(s);m=int(m);count=0;continue
        count+=1
        if k=='E':
            j,new,u,tries,alt,n,*lines=map(int,v)
            if a=='N' and m and alt>=0:
                w=[sum(bool(x&3) for x in q) for q in (lines[:n],lines[n:])]
                if w[0]!=w[1]:
                    sign=1 if w[0]<w[1] else -1
                    loss=lambda z:int((z&m)!=m)
                    d[s].append((sign*(loss(new)-loss(alt))/2,sign*(new.bit_count()-alt.bit_count())/8))
            m=new
        if count==128:f[s,t,r][a]=m
lines=open('summary.txt').readlines()
def check(name,values):
    v=mean(values);h=3.2*stdev(values)/sqrt(len(values))
    l=next(x for x in lines if x.startswith(name+' '))
    assert all(abs(float(x)-y)<1e-12 for x,y in zip(l.split()[-4:-1],[v,v-h,v+h]))
    print(name,len(values),v,v-h,v+h)
for i,k in enumerate(['damage','accuracy']):
    if len(d)>1:check(k,[mean(z[i] for z in g) for g in d.values()])
for k,fun in [('final',lambda x:x.bit_count()/4),('perfect',lambda x:int(x==15))]:
    for b in 'NP':
        samples=defaultdict(list)
        for (s,t,r),v in f.items():samples[s].append(fun(v['L'])-fun(v[b]))
        assert len(samples)==128
        check(k+' L'+b,[mean(l) for l in samples.values()])
