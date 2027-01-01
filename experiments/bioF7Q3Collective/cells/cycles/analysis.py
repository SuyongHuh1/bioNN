from collections import defaultdict
from pathlib import Path
import hashlib
Z=defaultdict(list)
with open('hashes.txt','w') as f:
    for mode in range(3):
        p=Path(str(mode)+'.dat')
        print(hashlib.sha256(p.read_bytes()).hexdigest(),p,file=f)
        for line in p.read_text().splitlines():
            m,dt,t,j,seed,y,*v=map(int,line.split())
            assert mode==m and seed==8001+len(Z[m,dt,t,j])
            Z[m,dt,t,j].append(v)
assert len(Z)==150
with open('result.txt','w') as f:
    print('mode interval type step direct transfer keep success cumulative anyFire',file=f)
    for k,rows in sorted(Z.items()):
        assert len(rows)==1000
        print(*k,*map(sum,list(zip(*rows))[:5]),sum(x[-1]>0 for x in rows),file=f)
with open('compare.txt','w') as f:
    print('interval type step sameOutcomeLatchVsInteger',file=f)
    for (m,d,t,j),rows in sorted(Z.items()):
        if m==1:print(d,t,j,sum(a[3]==b[3] for a,b in zip(rows,Z[2,d,t,j])),file=f)
