"""Exploratory decomposition of all N proposals and aggregate O-R gains."""
import glob,gzip,statistics as st,math
from collections import defaultdict,Counter
c=Counter();g=defaultdict(Counter)
for f in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(f,'rt'):
        k,*v=line.strip().split(',')
        if k=='S':s,t,r,a,m=v;m=int(m);continue
        if k!='E':continue
        j,p,q,tr,toss,use,n,*x=map(int,v)
        y=q if use else p
        g[s][a]+= (y&~m).bit_count()
        if a=='N':
            loss=m&~p
            if loss:
                c['all_damage']+=1
                name='single' if n==1 else 'no_pair' if q<0 else 'tie' if toss<0 else 'choice'
                c[name]+=1
                if q>=0 and not m&~q:c[name+'_avoided']+=1
            if q>=0:
                group='tie' if toss<0 else 'choice'
                if (m&~q).bit_count()!=(m&~p).bit_count():c[group+'_loss_diff']+=1
                if (q&~m).bit_count()!=(p&~m).bit_count():c[group+'_gain_diff']+=1
        m=y
print(c)
d=[(x['O']-x['R'])/4 for x in g.values()]
m=st.mean(d);h=3.2*st.stdev(d)/len(d)**.5
print('O-R gross gains per path',m,m-h,m+h)
