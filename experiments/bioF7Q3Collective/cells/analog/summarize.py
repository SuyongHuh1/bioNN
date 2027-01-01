import base64,zlib,hashlib
from pathlib import Path
with open('seeds.txt','w') as out:
 for name in [f'{i}-{m}' for i in (1,11501) for m in (0,1,2,3,4,5,8)]+['reset','fresh','pair','digital']:
    raw=Path(name+'.dat').read_bytes()
    rows=[list(map(int,x.split())) for x in raw.splitlines()]
    first=1 if name.startswith('1-') else 11501 if name.startswith('11501') or name=='reset' else 12501
    assert [r[0] for r in rows]==list(range(first,first+(100 if first==1 else 1000)))
    bits=bytes(sum(v<<j for j,v in enumerate(r[1:])) for r in rows)
    print(name,first,len(rows),hashlib.sha256(raw).hexdigest(),base64.b64encode(zlib.compress(bits)).decode(),file=out)
    if '-' not in name:print(name,*list(map(sum,zip(*rows)))[1:])
