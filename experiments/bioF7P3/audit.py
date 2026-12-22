import numpy as np,csv
from pathlib import Path
data={}
for i in range(104000,104064):
    for row in csv.reader(open(f'raw/{i}.csv')):
        s,a,p,t,*v=row
        if t!='1024':continue
        d=data.setdefault((i,a),{})
        if p=='0':d['A']=int(v[0])*25
        else:
            d['B']=int(v[1])*25
            d['minimum']=min(int(v[0]),int(v[1]))*25
assert len(data)==320
lines=[r.split() for r in Path('summary.txt').read_text().splitlines() if r.startswith('test ')]
assert len(lines)==8
for _,a,b,k,c,n,m,lo,hi,f in lines:
    v=np.array([data[i,a][k]-data[i,b][k] for i in range(104000,104064)])
    d=v.mean();h=3.5*np.sqrt(np.sum((v-d)**2)/4032)
    assert int(n)==np.count_nonzero(v)
    np.testing.assert_allclose([d,d-h,d+h],list(map(float,[m,lo,hi])),atol=.00000051,rtol=0)
    assert int(f)==(0 if int(n)<8 else 1 if d-h>int(c) else -1 if d+h<int(c) else 0)
print('320경로, 8개 구간 및 방향 검산 완료')
