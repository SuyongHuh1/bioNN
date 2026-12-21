"""Compare standard arm on earlier seeds; independently reconstruct paired contrasts."""
import sys,subprocess,csv,glob,gzip,math,statistics as st
from collections import defaultdict
def parse(stream):
    rows=iter(stream)
    for line in rows:
        tag,s,t,r,a,mask=line.strip().split(',');assert tag=='S'
        m=int(mask);edits=0
        for _ in range(128):
            row=next(rows).strip().split(',')
            if row[0]=='E':
                new=int(row[6])
                if a=='N':edits+=len(row)-7
                m=new
        yield (int(s),int(t),int(r)),a,(m,edits)
if sys.argv[1]=='audit':
    old={}
    for line in csv.reader(gzip.open('../bioF7Review1/seeds-58000-58015.csv.gz','rt')):
        if int(line[0])<58004 and line[3]=='I':old[tuple(map(int,line[:3]))]=(int(line[4]),int(line[12]))
    out=subprocess.check_output(['./run','58000','58004'],text=True)
    obs={k:pair for k,a,pair in parse(out.splitlines()) if a=='N'}
    assert old==obs and len(old)==16
    print('Review1 A masks and edit counts matched',len(old))
else:
    groups=defaultdict(lambda:defaultdict(list))
    for f in glob.glob('seeds-*.csv.gz'):
        for (s,t,r),a,(m,e) in parse(gzip.open(f,'rt')):
            groups[s][a].append(bin(m).count('1')/4)
    assert len(groups)==128
    for pair in ['ON','GO','DO','DG']:
        x,y=pair
        dif=[st.mean(g[x])-st.mean(g[y]) for g in groups.values()]
        m=st.mean(dif);h=3.2*st.stdev(dif)/math.sqrt(len(dif))
        row=next(l for l in open('summary.txt') if l.startswith('final '+pair+' '))
        assert max(abs(float(a)-b) for a,b in zip(row.split()[2:5],[m,m-h,m+h]))<1e-12
        print(pair,m,m-h,m+h)
