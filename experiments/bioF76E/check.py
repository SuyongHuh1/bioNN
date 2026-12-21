"""Recompute from published gzip files, without NumPy or choices.csv."""
import gzip,glob,statistics as st,collections
metrics='J S P B K same lost_any lost_end fixed_any fixed_end'.split()
data=[]
for file in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(file,'rt'):
        p=line.strip().split(',')
        if p[0]=='H':
            seed=int(p[1])
            base=int(p[4])
            priority=list(map(int,p[5]))
            score=[0]*5
            test=[[] for _ in score]
            old={j for j in range(4) if base>>j&1}
        if p[0]!='E':continue
        r,a,b,k,num,*path=map(int,p[1:])
        if a==0:
            score[k]+=bin(path[-1]).count('1')
        else:
            correct=[{j for j in range(4) if m>>j&1} for m in path]
            same=all(c==old for c in correct)
            keep=all(old<=c for c in correct)
            gain=bin(path[-1]//16).count('1')>bin(base//16).count('1')
            test[k].append([bin(path[-1]).count('1')/8,same and gain,keep,gain,keep and gain,same,
                len(set.union(*(old-c for c in correct))),len(old-correct[-1]),
                len(set.union(*(c-old for c in correct))),len(correct[-1]-old)])
            if r==11 and k==4:
                pick=max(priority,key=lambda j:score[j])
                data.append((seed,len(old),[test[pick],sum(test[:4],[]),test[4]]))
parts=open('summary.txt').read().split('A>= ')[1:]
assert len(parts)==2
for sub,block in zip((0,3),parts):
    for j,label in enumerate(metrics):
        pool=collections.defaultdict(list)
        for s,n,arms in data:
            if n>=sub:pool[s].append([st.mean(z[j] for z in arm) for arm in arms])
        avg=[[st.mean(v) for v in zip(*group)] for group in pool.values()]
        values=[st.mean(v) for v in zip(*avg)]
        for k in [1,2]:
            dif=[a[0]-a[k] for a in avg]
            m=st.mean(dif)
            h=3.2*st.stdev(dif)/len(dif)**.5
            values.extend([m,m-h,m+h])
        target=next(s for s in block.splitlines() if s.startswith(label+' ')).split()[1:]
        assert len(target)==9 and all(abs(float(x)-y)<5.1e-9 for x,y in zip(target,values)),label
    print('Verified',sub,len(pool),'seeds',sum(map(len,pool.values())),'conditions')
