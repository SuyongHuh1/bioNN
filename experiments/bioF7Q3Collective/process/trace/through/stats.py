"""Recompute aggregates. All pairs are matched by seed, including all failures."""
from pathlib import Path
from hashlib import sha256
import numpy as np,pandas as pd,sys
stage,root=sys.argv[1],Path(sys.argv[2])
assert stage in ('test','dev')
lo,n=(1820101,256) if stage=='test' else (1819901,4)
def read(key):
    f=root/(stage+'-'+key+'.csv')
    d=pd.read_csv(f)
    print(f.name,len(d),sha256(f.read_bytes()).hexdigest())
    assert set(d.seed)==set(range(lo,lo+n))
    return d
a,b=read('pairs'),read('triples')
assert len(a)==10*n and not a.duplicated(['arm','case','seed']).any()
assert len(b)==24*n and not b.duplicated(['omit','special','seed','polarity']).any()
assert (a.joint==a.reading*a.writing).all()
assert (a.reading==a.common*a.read*a.swapRead*a.zeroReadFails*a.restored).all()
assert (a.writing==a.common*a.old*a.learn*a.swapLearn*a.zeroLearnFails*a.keep).all()
assert (b.joint==b.f*b.g*b.old*b.common).all()
def wilson(x):
    p=x.mean();z=1.959963984540054
    center=p+z*z/(2*n);radius=z*np.sqrt((p*(1-p)+z*z/(4*n))/n)
    ci=np.clip(np.array([center-radius,center+radius])/(1+z*z/n),0,1)
    return f'{100*p:.2f} [{100*ci[0]:.2f},{100*ci[1]:.2f}]',ci[0]>.8
rng=np.random.default_rng(20270102)
samples=rng.integers(n,size=(10000,n))
def diff(x,y):
    assert x.index.equals(y.index)
    z=(x-y).to_numpy()*100.
    l,h=np.quantile(z[samples].mean(axis=1),[.025,.975])
    return f'{z.mean():+.2f} [{l:+.2f},{h:+.2f}]'
def frame(arm,key):
    t=a[(a.arm==arm)&(a.case==key)].set_index('seed').sort_index()
    assert len(t)==n
    return t
main=frame('L','d0');A=frame('L','tailA');B=frame('L','tailB')
print('Wilson % (denominator',n,'seeds)')
for name,x in [('primary',main.joint),('both tails',A.joint*B.joint),
               ('both transfer F and G',A.genF*A.genG*B.genF*B.genG)]:
    w,pass80=wilson(x)
    print(name,x.sum(),w,'gate='+str(pass80) if name!='both transfer F and G' else 'descriptive')
cols=a.columns[3:21]
print('Pairs: successes out of',n,'seeds. zero*Fails=absence of full normal solution after erasure')
print('arm case',' '.join(cols))
for (arm,key),t in a.groupby(['arm','case'],sort=False):
    print(arm,key,*[int(t[k].sum()) if t[k].min()>=0 else '-' for k in cols])
print('Mean first write and diagnostic errors (all seeds with a valid common response)')
print('arm case n dz updateNorm selfGain crossGain selfMinusCross predicted maxErrZ maxErrUpdate maxErrGain')
for (arm,key),t in a[a.common==1].groupby(['arm','case'],sort=False):
    vals=[t.dz.mean(),t['update'].mean(),t.selfGain.mean(),t.crossGain.mean(),
          (t.selfGain-t.crossGain).mean(),t.predGain.mean(),t.errZ.max(),t.errUpdate.max(),t.errGain.max()]
    print(arm,key,len(t),*[f'{v:.9g}' for v in vals])
print('Paired bootstrap pp (seed as unit, 10000, 20270102)')
for key in ['d0','tailA','tailB']:
    x,y=frame('L',key),frame('F',key)
    print(key,'L minus fixed U, joint',diff(x.joint,y.joint))
    print(key,'both-side minus single-side G, incl F retention',diff(x.learn*x.keep,x.single))
for k in ['d1','d2','d4','d8','tailA','tailB']:
    print('d0 minus',k,'joint',diff(main.joint,frame('L',k).joint))
print('Triple: each column requires BOTH polarities on each seed. Denominator',n)
print('omit special position common old fBranch gBranch f g joint')
for (omit,spec,pos),t in b.groupby(['omit','special','position']):
    z=t.groupby('seed')[['common','old','fBranch','gBranch','f','g','joint']].min()
    assert len(z)==n and len(t)==2*n
    print(omit,spec,pos,*z.sum().astype(int))
print('Triple max affine error',b.errAffine.max())
print('Triple middle forward, raw rows with all three branches solved F/G',
      b[b.position==1].fBranch.sum(),b[b.position==1].gBranch.sum(),'of',(b.position==1).sum())
assert max(a.errZ.max(),a.errGain.max(),a.errUpdate.max(),b.errAffine.max())<1e-5
