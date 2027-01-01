from collections import defaultdict
from pathlib import Path
import hashlib
with open('follow.txt','w') as f:
    print('cohort dt type step success cumulative anyFire',file=f)
    for name,first in [('depart',8001),('fresh',9001)]:
        p=Path(name+'.dat')
        z=defaultdict(list)
        for line in p.read_text().splitlines():
            m,d,t,j,s,y,a,b,c,ok,all_,fire=map(int,line.split())
            assert s==first+len(z[d,t,j])
            z[d,t,j].append((ok,all_,int(fire>0)))
        assert len(z)==50 and all(len(v)==1000 for v in z.values())
        for k,v in sorted(z.items()):print(name,*k,*map(sum,zip(*v)),file=f)
        print('#',name,hashlib.sha256(p.read_bytes()).hexdigest(),file=f)
