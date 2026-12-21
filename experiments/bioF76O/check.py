"""Independent check on uncompressed simulator logs and packed raw records."""
import gzip,glob,statistics as st,math,collections
from pathlib import Path
groups=[collections.defaultdict(list) for _ in range(2)]
for path in sorted(glob.glob('seeds-*.csv.gz')):
    raw=gzip.open(path,'rb').read()
    first=int(path.split('-')[1])
    if Path(str(first)+'.csv').exists():
        assert raw==b''.join(Path(str(i)+'.csv').read_bytes() for i in range(first,first+16))
    for row in raw.decode().splitlines():
        tag,*a=row.split(',')
        if tag=='B':s=int(a[0])
        if tag=='H':moved=[]
        if tag=='D':moved.append(a[0]!=a[1])
        if tag=='Z':z=int(a[0])
        if tag not in ('P','C') or not any(moved):continue
        m=int(a[0])
        bits=lambda n:bin(n).count('1')
        gain=int(bits(m//16)>bits(z//16))
        keep=int((m&z&15)==(z&15))
        v=sum(1-math.exp(-float(p)/16) for p in a[2::2])/4
        scores=[gain,bits(m)/8,keep*gain,v]
        if tag=='P':ref=scores
        else:
            delta=[i-j for i,j in zip(ref,scores)]
            groups[0][s].append(delta)
            if all(moved):groups[1][s].append(delta)
for i,g in enumerate(groups):
    for name,vals in zip(['gain','J','K','V'],zip(*[list(map(st.mean,zip(*r))) for r in g.values()])):
        m=st.mean(vals);h=3.2*st.stdev(vals)/len(vals)**.5
        line=[r for r in open('summary.txt') if r.startswith(name+' ')][i]
        assert max(abs(float(x)-y) for x,y in zip(line.split()[5:8],[m,m-h,m+h]))<5.1e-10
        print(i,name,m,m-h,m+h)
