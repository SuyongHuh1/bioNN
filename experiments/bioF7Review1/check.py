"""Independent tally of pre-registered endpoints."""
import csv,gzip,glob
from collections import Counter
from statistics import mean,stdev
from math import sqrt
rows={}
for f in glob.glob('seeds-*.csv.gz'):
    for l in gzip.open(f,'rt'):
        a=l.strip().split(',')
        s=int(a[0]);arm=a[3]
        old,pre,A,B=[int(x) for x in a[4:8]]
        n=lambda x:bin(x).count('1')
        v=(n(A)+n(B))/8
        ok=n(old)>2 and a[-1]==('%x'%old)*128 and n(B)>n(pre) and int(a[11])!=0
        rows.setdefault((s,arm),[]).append((v,int(ok)))
assert len(rows)==512 and all(len(v)==4 for v in rows.values())
summary=open('summary.txt').read().splitlines()
for k,name in enumerate(['J','strong']):
    for other in ['I','W','P']:
        diffs=[]
        for seed in range(58000,58128):
            avg=lambda a:sum(t[k] for t in rows[seed,a])/4
            diffs.append(avg('WP')-avg(other))
        m=mean(diffs);e=3.2*stdev(diffs)/sqrt(128)
        line=next(l for l in summary if l.startswith(name+' WP-'+other+' '))
        assert all(abs(x-float(y))<1e-12 for x,y in zip([m,m-e,m+e],line.split()[2:5]))
        print(name,'WP-'+other,m,m-e,m+e)
