from collections import defaultdict
from pathlib import Path
import sys
z=defaultdict(dict)
for p in sys.argv[1:]:
    for line in Path(p).read_text().splitlines():
        m,b,i,*r=map(int,line.split())
        assert i not in z[m,b] and len(r)==9
        z[m,b][i]=r
print("stage bits N init ABA ABCA exceptions 31 13 40 rapid prior_pct")
for k,d in sorted(z.items()):
    a=list(map(sum,zip(*d.values())))
    print(*k,len(d),*a[:-1],round(a[-1]/len(d)/504*100,4))
