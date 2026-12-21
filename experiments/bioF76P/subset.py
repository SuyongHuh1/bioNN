"""Exploratory breakdown of the 327 initially wrong common cues."""
import gzip,glob,statistics as st,math
from collections import defaultdict
G=defaultdict(lambda:defaultdict(list))
for file in sorted(glob.glob('seeds-*.csv.gz')):
    for row in gzip.open(file,'rt'):
        tag,*a=row.strip().split(',');v=list(map(int,a))
        if tag=='S':
            s,t,r,I,A,R,F,*_=v;score={};steps={}
        if tag=='Z':score[v[0]]=v[3:]
        if tag!='T':continue
        arm,i,k,n,e,m,b=v
        if not (A&~(R|F|I))&(1<<i):continue
        steps.setdefault(arm,{})
        steps[arm][i,k]=n
        if arm==2:
            group='close' if R.bit_count()==F.bit_count() and abs(score[0][i]-score[1][i])<=4 else 'other'
            for name in ('all',group):G[name][s].append([steps[a][i,k] for a in range(3)])
for key,p in G.items():
    x=[list(map(st.mean,zip(*v))) for v in p.values()]
    print(key,len(p),sum(map(len,p.values()))//4,'R F I',*map(st.mean,zip(*x)))
    d=[a-b for a,b,c in x];h=3.2*st.stdev(d)/len(x)**.5
    print('R-F',st.mean(d),st.mean(d)-h,st.mean(d)+h)
