"""Reconstruct trajectories and contrasts from raw masks independently."""
import glob,gzip,statistics as st,math
from collections import defaultdict
out=defaultdict(lambda:defaultdict(list))
for path in glob.glob('seeds-*.csv.gz'):
    for row in gzip.open(path,'rt'):
        tag,*a=row.strip().split(',')
        if tag=='S':
            s,t,r,arm,m=a;m=int(m);idx=0;continue
        idx+=1
        if tag=='E':
            j,p,q,retries,toss,used,veto,n,*x=map(int,a)
            if not veto:m=[p,q][used]
        if idx==128:out[s][arm].append(m)
assert len(out)==128 and all(len(v)==4 for g in out.values() for v in g.values())
summary=open('summary.txt').read().splitlines()
for metric,fn in [('final',lambda y:y.bit_count()/4),('perfect',lambda y:int(y==15))]:
    for label in 'TO VO GT GV GTOV GN XN UG UX ON'.split():
        values=[]
        for g in out.values():
            avg={k:st.mean(map(fn,v)) for k,v in g.items()}
            values.append(avg['G']-avg['T']-(avg['V']-avg['O']) if label=='GTOV' else avg[label[0]]-avg[label[1]])
        m=st.mean(values);h=3.2*st.stdev(values)/math.sqrt(len(values))
        line=next(l for l in summary if l.startswith(metric+' '+label+' '))
        assert all(abs(a-float(b))<1e-12 for a,b in zip([m,m-h,m+h],line.split()[-4:-1]))
        print(metric,label,len(values),m,m-h,m+h)
