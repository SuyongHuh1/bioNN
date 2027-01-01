import csv
from collections import defaultdict
from statistics import mean
for name in ['damage','extra','multi']:
    groups=defaultdict(list)
    with open(name+'.csv') as f:
        rows=csv.reader(f)
        h=next(rows)
        n=h.index('event' if name=='multi' else 'normal')
        for row in rows:
            seed,*v=map(int,row)
            k=tuple(v[:n-1])
            val=v[n-1:]
            if name=='multi':
                den=[84,28,2592,2592,2592,val.pop()]
            else:
                t=4 if name=='extra' and k[2]!=2 else 12
                den=[1,t,t,t]
            groups[k].append([a/b for a,b in zip(val,den)])
    with open(name+'.txt','w') as out:
        print(*h[1:-2],'rareFinal',file=out) if name=='multi' else print(*h[1:],file=out)
        for k,vs in sorted(groups.items()):
            assert len(vs)==500
            print(*k,*(round(100*mean(x),3) for x in zip(*vs)),file=out)
