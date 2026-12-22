import csv, numpy as np
from pathlib import Path
from collections import defaultdict
m=defaultdict(list)
with open('metrics.csv') as f:
    for r in csv.reader(f):
        m[int(r[0])].append(r)
# 각 시드의 이진 자료에서 T0/T5의 길이는 동일한 고정 시드 배선 생성기로 별도 확인한다.
size=np.loadtxt('sizes.txt',dtype=int).reshape(32,2)
u,v=np.triu_indices(8,1)
for idx,(s,rows) in enumerate(m.items()):
    assert s==101000+idx and len(rows)==192
    data=np.fromfile(f'raw/{s}.bin',dtype='u1')
    pos=0
    for t,n in zip([0,5],size[idx]):
        for rev in range(2):
            for l in (0,4096):
                X=np.unpackbits(data[pos:pos+n*72].reshape(8,n,9,1),axis=3,bitorder='little').astype(bool)
                pos+=n*72
                # 각 상태의 첫 문항 비교를 틱 단위 배열로 독립 재계산한다.
                r=rows.pop(0)
                assert list(map(int,r[:8]))==[s,t,rev,l,0,1,0,0]
                del rows[:23]
                A=X[:2,:,1:,:]
                lag=np.stack([(A[:,:,u,max(0,-d):min(8,8-d)]&A[:,:,v,max(0,d):min(8,8+d)]).any(-1) for d in range(-3,4)],axis=-1)
                for o,Y in enumerate((X[:2,:,0,:],A,lag)):
                    a,b=Y
                    i=(a&b).sum(-1)
                    z=(a|b).sum(-1)
                    x,y=a.sum(-1),b.sum(-1)
                    keep=(x==y)&(x>0)&(x<Y.shape[-1])
                    vals=[((x>0)&(y>0)).sum(),(z>0).sum(),i.sum(),z.sum(),(i[keep]/z[keep]).sum(),keep.sum()]
                    np.testing.assert_allclose(vals,list(map(float,r[8+6*o:14+6*o])),rtol=1e-10)
    assert pos==len(data)
assert len(m)==32
print('256개 상태 표본 검산 완료')
