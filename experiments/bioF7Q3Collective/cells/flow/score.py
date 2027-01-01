import sys,zlib,base64
from pathlib import Path
first,N=map(int,sys.argv[1:])
print('mode ABA ABCA 22 31 13 40 rapidABA rapidABCA noRestABA noRestABCA')
with open(f'{first}.txt','w') as out:
 for mode in range(7):
    s=Path(f'{first}-{mode}.dat').read_bytes()
    rows=[list(map(int,x.split())) for x in s.splitlines()]
    assert [r[0] for r in rows]==list(range(first,first+N))
    assert all(len(r)==11 for r in rows)
    print(mode,*list(map(sum,zip(*rows)))[1:])
    print(mode,base64.b64encode(zlib.compress(s)).decode(),file=out)
