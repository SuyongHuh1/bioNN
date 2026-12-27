"""Check full outputs and replay prefixes. Emit a compact raw event record."""
from pathlib import Path
import sys,struct
from diff import scan
plain,trace,replay=map(Path,sys.argv[1:])
raw=Path('../bioF7L18R/raw.csv').read_text().splitlines()
for m,seed,step,q in [('B',89030,5166,728),('K',89032,2999,3116)]:
    expected=[','.join(r.split(',')[2:]) for r in raw if r.startswith('noteacher,'+m+',') and r.split(',')[3]==str(seed)]
    assert len(expected)==32
    for i in 'SNO':
        name=i+'.'+m
        data=(plain/name).read_bytes()
        if i!='N':assert data.decode().splitlines()==expected
        if i!='O':assert data==(trace/name).read_bytes()
        print(name);print(data.decode(),end='')
    scan(trace,m)
    def detail(i,n):
        return (trace/f'{i}.{m}.0.0.{n}').read_text().splitlines()
    for a,b in zip(detail('S',2),detail('N',2)):
        if a!=b:
            assert a.startswith('back ') and a.split()[:-1]==b.split()[:-1]
            for r in [a,b]:print(r,struct.pack('>f',float.fromhex(r.split()[-1])).hex())
            break
    cands=[]
    for i in 'SN':
        n=64 if m=='B' else 4
        rows=[r for r in detail(i,n) if r.startswith('candidate')]
        cands.append(rows)
    for a,b in zip(*cands):
        def direction(r):return float.fromhex(r.split()[3])>=float.fromhex(r.split()[4])
        if direction(a)!=direction(b):
            print('direction',a,b);break
    bits=[]
    for i in 'SN':
        name=i+'.'+m
        prefix='0 0 ' if m=='B' else '5 1 '
        whole=[r for r in (trace/(name+'.log')).read_text().splitlines() if r.startswith(prefix)]
        block=[]
        for r in (replay/(name+'.log')).read_text().splitlines():
            if r.startswith(prefix):
                k=int(r.split()[2])
                assert r==whole[k-1],(name,k)
                if k==step:
                    print(name,'event')
                    for line in block:
                        f=line.split()
                        if (f[0]=='candidate' and f[2]==str(q)) or f[0] in ('gate','pick') or (f[0]=='draw' and f[2] in ('728','3116','3180','3182','3187')):print(line)
                    print(r)
                if k==step+1:
                    print(r);break
                block=[]
            else:block.append(r)
        assert k==step+1
        bits.append((replay/name).read_bytes())
    j=next(j for j,(u,v) in enumerate(zip(*bits)) if u!=v)
    x,y=[a[j] for a in bits];bit=((x^y)&-(x^y)).bit_length()-1
    assert j//2944+(5166 if m=='B' else 1)==step+1
    print('first fire: step,tick,cell,S,N',step+1,j//64%46,8*(j%64)+bit,x>>bit&1,y>>bit&1)
