from pathlib import Path
from statistics import mean,stdev
import hashlib,base64,zlib
def read(f):
    return [list(map(int,r.split())) for r in Path(f).read_text().splitlines()]
with open('seed_data.txt','w') as save:
 for m in range(6):
    c=read(f'check{m}.dat');g=read(f'g{m}.dat')
    assert [r[2] for r in c]==list(range(10001,11001))
    assert [r[0] for r in g]==list(range(11001,11501))
    if not m:C=c;G=g
    diff=[100*(r[2]-s[2])/28 for r,s in zip(g,G)]
    print(m,'seen/unseen/delta/paired_SE_pp',*(round(x,3) for x in [sum(r[1] for r in g)/280,sum(r[2] for r in g)/140,mean(diff),stdev(diff)/len(g)**.5]))
    print('paired gains/losses',[(sum(a[j]>b[j] for a,b in zip(c,C)),sum(a[j]<b[j] for a,b in zip(c,C))) for j in range(4,9)])
    for name,rows in [('check',c),('g',g)]:
        raw=Path(f'{name}{m}.dat').read_bytes()
        coded=base64.b64encode(zlib.compress(raw,9))
        assert zlib.decompress(base64.b64decode(coded))==raw
        print(name,m,hashlib.sha256(raw).hexdigest(),coded.decode(),file=save)
