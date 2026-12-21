"""Independently reconstruct final outcomes and immediate pair differences."""
import glob,gzip,statistics as st,math
from collections import defaultdict
out=defaultdict(lambda:defaultdict(list))
pairs=defaultdict(list)
for path in glob.glob('seeds-*.csv.gz'):
    for row in gzip.open(path,'rt'):
        tag,*a=row.strip().split(',')
        if tag=='S':
            s,t,r,arm,m=a;m=int(m);idx=0;continue
        idx+=1
        if tag=='E':
            j,p,q,retries,toss,used,n,*x=map(int,a)
            if arm in 'NL' and m and q>=0:
                dl=sum(bool(i&3) for i in x[:n])-sum(bool(i&3) for i in x[n:])
                if dl:
                    d=1 if dl<0 else -1
                    pairs[arm,s].append([d*(int((p&m)!=m)-int((q&m)!=m))/2,d*(p.bit_count()-q.bit_count())/8])
            m=[p,q][used]
        if idx==128:out[s][arm].append(m)
assert len(out)==128 and all(len(v)==4 for g in out.values() for v in g.values())
summary=open('summary.txt').read().splitlines()
def check(label,values):
    m=st.mean(values);h=3.2*st.stdev(values)/math.sqrt(len(values))
    line=next(l for l in summary if l.startswith(label+' '))
    assert all(abs(a-float(b))<1e-12 for a,b in zip([m,m-h,m+h],line.split()[-4:-1]))
    print(label,len(values),m,m-h,m+h)
for metric,fn in [('final',lambda y:y.bit_count()/4),('perfect',lambda y:int(y==15))]:
    for a,b in ['LR','OR','LN']:
        check(metric+' '+a+b,[st.mean(map(fn,g[a]))-st.mean(map(fn,g[b])) for g in out.values()])
for a in 'NL':
    for j,n in enumerate(['damage','accuracy']):
        check(a+' '+n,[st.mean(row[j] for row in v) for (arm,s),v in pairs.items() if arm==a])
