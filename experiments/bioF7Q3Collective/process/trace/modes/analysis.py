"""Post hoc checks. All columns use the same seeds within each stage."""
from pathlib import Path
from collections import Counter
import pandas as pd
import numpy as np
import sys

# Each possible first ray of an open semicircle. No two rays are collinear.
x,y=1,0
v=[]
for d in range(33):
    v.append((x,y))
    x,y=2*x-3*y,3*x+2*y
cross=lambda a,b:a[0]*b[1]-a[1]*b[0]
assert all(cross(a,b)!=0 for j,a in enumerate(v) for b in v[j+1:])
n=[1+sum(cross(a,b)>0 for b in v) for a in v]
print('R open semicircle: count and frequency',sorted(Counter(n).items()))
assert max(n)==18
root=Path(sys.argv[1])
p=pd.read_csv(root/'repeat-pair.csv')
z=p[p.task=='AB'].copy()
for arm in ['L','R','V','K','A','T','S','W','P']:
    x=z[z.arm==arm]
    mat=x.pivot(index='seed',columns='d',values='joint').to_numpy()
    assert mat.shape==(256,33)
    good=mat.sum(axis=1)
    print(arm,'seeds >18, all, recover, lengths reversed, total joint',
          (good>18).sum(),(good==33).sum(),(np.diff(mat,axis=1)>0).any(axis=1).sum(),
          (x.revF&x.revG&x.common).sum(),good.sum())
p=pd.read_csv(root/'diagnosis.csv')
rng=np.random.default_rng(1843000)
def ci(x):
    v=x.to_numpy()
    a=rng.integers(0,len(v),size=(20000,len(v)))
    return '%.3f [%.3f, %.3f]'%(100*v.mean(),*(100*np.quantile(v[a].mean(axis=1),[.025,.975])))
def col(arm,k,key='normal'):
    return p[(p.arm==arm)&(p.intervention==k)].set_index('seed')[key].sort_index()
for k in ['moveU','moveV']:
    mask=col('T',k,'moved')==1
    assert mask.equals(col('A',k,'moved')==1)
    for a in ['A','T']:
        before=col(a,'intact')[mask]
        after=col(a,k)[mask]
        print(k,a,len(before),'before -> after',before.sum(),after.sum(),'diff pp',ci(after-before))
    print(k,'T-A after pp',ci(col('T',k)[mask]-col('A',k)[mask]))
for a in 'AT':
    print(a,'inactive minus equal-size random, reversed pp',ci(col(a,'inactive','reverse')-col(a,'random','reverse')))
for name,last in [('A',-1),('T',1)]:
    P=np.roll(np.eye(4),1,axis=1)*np.array([-1,-1,-1,last])[:,None]
    mat=np.eye(4)/2+7*P/16
    print(name,'all active radius',round(max(abs(np.linalg.eigvals(mat))),10))
    for i in range(15):
        on=np.array([i>>j&1 for j in range(4)],bool)
        M=np.where(on[:,None],mat,(31/32)*np.eye(4))
        assert np.allclose(np.poly(M),np.poly(np.where(on,.5,31/32)))
        assert np.linalg.norm(M,np.inf)==31/32
print('All 30 partial/zero masks checked')
