import numpy as np
from pathlib import Path
import csv
vals={}
for s in range(103000,103064):
    with open(f'raw/{s}.csv') as f:
        for r in csv.reader(f):
            if r[3]!='512':continue
            v=vals.setdefault((s,r[1]),{})
            n=int(r[5])
            if r[2]=='A':
                tp,fp,fn=map(int,r[8:11])
                v['A512_item']=n*25.
                v['A512_f1']=100*tp/(tp+(fp+fn)*.5)
            if r[2]=='X':
                v['X512_item']=n*25.
                v['X512_end']=100.*(r[7]=='2')
            if r[2]=='B':v[r[4]]=n
for v in vals.values():v['both']=100.*(v['A']+v['B']==8)
assert len(vals)==384
lines=[l.split() for l in Path('summary.txt').read_text().splitlines() if l.startswith('test ')]
assert len(lines)==9
for _,a,b,k,threshold,n,m,lo,hi,flag in lines:
    x=np.array([vals[s,a][k]-(0 if b=='absolute' else vals[s,b][k]) for s in range(103000,103064)])
    assert np.count_nonzero(x)==int(n)
    d=x.mean();h=3.5*np.sqrt(np.sum((x-d)**2)/(63*64))
    np.testing.assert_allclose([d,d-h,d+h],list(map(float,[m,lo,hi])),rtol=0,atol=.00000051)
    f=0 if int(n)<8 and b!='absolute' else (1 if d-h>float(threshold) else -1 if d+h<float(threshold) else 0)
    assert int(flag)==f
print('384개 시드·방법 조합, 9개 사전 비교 검산 완료')
