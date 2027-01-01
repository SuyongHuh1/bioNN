from collections import defaultdict
import hashlib,base64,zlib,math
from pathlib import Path
z=defaultdict(dict)
with open('hashes.txt','w') as h, open('seeds.txt','w') as f:
    for name in ('base','new','flat'):
        path=Path(name+'.dat')
        print(hashlib.sha256(path.read_bytes()).hexdigest(),path,file=h)
        for line in path.read_text().splitlines():
            order,case,seed,*row=map(int,line.split()[3:])
            assert len(row)==9
            z[name,order,case][seed]=row
    assert len(z)==88
    for key,rows in sorted(z.items()):
        assert sorted(rows)==list(range(5001,6001))
        data=bytes(x for seed in sorted(rows) for x in rows[seed])
        packed=base64.b64encode(zlib.compress(data,9))
        assert zlib.decompress(base64.b64decode(packed))==data
        print(*key,packed.decode(),file=f)
with open('results.txt','w') as f:
    print('model order case init fired imm rest5 A B direct all4 oldCorrect_of72000',file=f)
    for k,rows in sorted(z.items()):
        col=list(zip(*rows.values()))
        sums=list(map(sum,col));sums[1]=sum(x>0 for x in col[1])
        print(*k,*sums,file=f)
with open('paired.txt','w') as f:
    print('order case improved worsened delta_pp paired_se_pp',file=f)
    for _,order,case in sorted(k for k in z if k[0]=='new'):
        d=[z['new',order,case][i][3]-z['base',order,case][i][3] for i in range(5001,6001)]
        se=math.sqrt((sum(x*x for x in d)-sum(d)**2/1000)/(999*1000))
        print(order,case,d.count(1),d.count(-1),sum(d)/10,round(100*se,3),file=f)
