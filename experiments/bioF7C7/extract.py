import gzip,csv,hashlib
from pathlib import Path
for i in (2,3,4):
    root=Path('../bioF7C'+str(i))
    seen=set()
    for line in (root/'raw.sha256').read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha
        with gzip.open(root/name,'rt') as f:
            rows=csv.reader(f)
            for tag,s,t,r,a,m in rows:
                assert tag=='S'
                if a=='N':
                    key=int(s),int(t),int(r)
                    assert key not in seen
                    seen.add(key)
                    print(tag,s,t,r,a,m)
                for _ in range(128):
                    k,j,*v=next(rows)
                    if a!='N': continue
                    if k=='C': print(k,j)
                    else:
                        assert k=='E'
                        n=int(v[i+2])
                        print(k,j,v[0],n,*v[i+3:i+3+n])
    start=58000+1000*i
    assert seen=={(s,t,r) for s in range(start,start+128) for t in (0,5) for r in (0,1)}
