import csv,glob,statistics as st
from pathlib import Path
assert Path('dev.csv').read_bytes()==Path('ref.csv').read_bytes()
data={}
for path in glob.glob('raw/*.csv'):
    lines=Path(path).read_text().splitlines()
    assert len(lines)==60
    for row in lines:
        s,t,r,a,l,*v=map(int,row.split(','))
        assert s==int(Path(path).stem)
        data[s,t,r,a,l]=v
assert len(data)==1920
with open('cases.csv') as f:
    cases=list(csv.DictReader(f))
assert len(cases)==384
for d in cases:
    s,t,r,a=[int(d[k]) for k in ['seed','type','rev','arm']]
    end=data[s,t,r,a,4096]
    assert int(d['errors'])==end[-2]
    assert int(d['writes'])==end[2]+end[3]
    assert int(d['success'])==(end[:2]==[15,15])
    assert d['hit']==(str(end[-1]) if d['success']=='1' else '')
    for l in [0,128,1024,4096,-1]:
        x=data[s,t,r,a,l]
        assert float(d['J'+str(l)])==sum((m>>b)&1 for m in x[:2] for b in range(4))*12.5
for a in (0,1):
    for k in ['success','errors','J-1','J4096']:
        vals=[]
        for s in range(101000,101032):
            vals.append(sum((1 if int(d['arm'])==2 else -1)*float(d[k]) for d in cases if int(d['seed'])==s and int(d['arm']) in (2,a))/4*{'success':100,'errors':-1}.get(k,1))
        m=sum(vals)/32
        h=3.5*(sum((v-m)**2 for v in vals)/992)**.5
        entry=next(line.split() for line in Path('summary.txt').read_text().splitlines() if line.startswith(f'{a} {k} '))
        assert all(abs(float(z)-v)<0.000051 for z,v in zip(entry[4:7],[m,m-h,m+h]))
print('검증 완료')
