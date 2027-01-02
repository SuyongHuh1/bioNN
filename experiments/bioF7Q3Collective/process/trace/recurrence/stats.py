"""Paired, whole-seed analysis. Emit aggregates only."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from run import stages

folder=Path(sys.argv[1])
stage=sys.argv[2]
start,n,arms=stages[stage]
seeds=list(range(start,start+n))
def read(name,keys,levels):
    x=pd.read_csv(folder/(stage+'-'+name+'.csv'))
    assert np.isfinite(x.select_dtypes('number')).all().all()
    assert not x.duplicated(['arm','seed',*keys]).any()
    assert set(x.arm)==set(arms) and sorted(x.seed.unique())==seeds
    assert x.groupby(['arm','seed']).size().eq(levels).all()
    return x
p=read('pair',['case'],11)
t=read('triple',['omit','position','polarity'],24)
u=read('time',['d'],33)
if stage=='old':
    for name,df,keys in [('pairs',p,['seed','case']),('triples',t,['seed','omit','position','polarity'])]:
        ref=pd.read_csv(Path(sys.argv[3])/('test-'+name+'.csv'))
        if name=='pairs':
            ref=ref[ref.arm=='L']
            df=df[df.case.isin(ref.case)]
        canon=lambda a:a[ref.columns].sort_values(keys).reset_index(drop=True)
        pd.testing.assert_frame_equal(canon(ref),canon(df),check_exact=True)
        print('Through exact',name,len(ref),len(ref.columns))
    sys.exit()
assert t.bad.max()==0
invalid=p[p.bad==1]
assert invalid.loc[:,'common':'hold'].eq(0).all().all()
assert invalid.loc[:,'genF':'back'].eq(-1).all().all()
assert invalid.arm.eq('H').all() and invalid['case'].isin(['d1','d2','d4','d7','d8','d9','d16','d32']).all()
p.loc[p.bad==1,'dz':'errGain']=np.nan
print('Nonfinite cases retained as failures, continuous diagnostics unavailable')
for key,g in invalid.groupby(['arm','case']): print(*key,len(g))
assert p.joint.eq(p.reading&p.writing).all()
assert t.joint.eq(t.common&t.old&t.f&t.g).all()
assert u.joint.eq(u.common&u.f&u.g).all()
def byseed(frame):
    x=frame.groupby('seed').joint.min()
    assert x.index.tolist()==seeds
    return x.to_numpy()
def wilson(v):
    q=v.mean()
    z=1.959963984540054
    half=z*np.sqrt(q*(1-q)/n+z*z/(4*n*n))
    return (np.array([-half,half])+q+z*z/(2*n))/(1+z*z/n)
def count(x):
    return ' '.join(map(str,x.sum().tolist()))
def describe(x):
    return '%3d/%d %.3f [%.3f, %.3f]'%(x.sum(),n,100*x.mean(),*(100*wilson(x)))
def matrix(arm):
    a=p[p.arm==arm]
    mid=t[(t.arm==arm)&(t.position==1)]
    time=u[(u.arm==arm)&u.d.isin([7,8,9])]
    return dict(d8=byseed(a[a.case=='d8']),middle=byseed(mid),
                d0=byseed(a[a.case=='d0']),transfer=byseed(time))
v={a:matrix(a) for a in arms}
print('Seed successes, percent, Wilson 95%')
for k in v['R']:
    for a in arms: print(k,a,describe(v[a][k]))
if stage=='test':
    rng=np.random.default_rng(20270103)
    indices=rng.integers(0,n,(20000,n))
    def compare(k,other,q):
        d=v['R'][k]-v[other][k]
        ci=np.quantile(d[indices].mean(axis=1),[q,1-q])
        print('%s R-%s %.3f [%.3f, %.3f] pp, wins %d losses %d'%(k,other,100*d.mean(),*(100*ci),sum(d==1),sum(d==-1)))
        return ci[0]
    flags=[]
    print('Six primary contrasts, paired bootstrap, each tail 0.05/12')
    for k in ('d8','middle'):
        ci=[compare(k,a,.05/12) for a in 'LHC']
        flags.extend([min(ci)>0,wilson(v['R'][k])[0]>=.8])
    print('Secondary paired interval 95%')
    flags.extend([compare('d0','L',.025)>=-.05,wilson(v['R']['transfer'])[0]>=.8])
    print('d8 superiority, reliability, middle superiority, reliability, d0 NI, transfer, integrated')
    print(*map(bool,flags),all(flags))
for arm in arms:
    x=p[p.arm==arm]
    y=t[t.arm==arm]
    z=u[u.arm==arm]
    print('\n',arm,'pairs. counts /',n,'then median distance and predicted first-step advantage')
    cols='common read swapRead zeroReadFails restored old learn swapLearn zeroLearnFails keep reading writing joint single hit hold'.split()
    print('case',*cols,'dz predGain')
    for k,m in x.groupby('case',sort=False):
        print(k,count(m[cols]),'%.8g %.8g'%(m.dz.median(),m.predGain.median()))
        if k.startswith('tail'):
            print(k,'genF genG both',m.genF.sum(),m.genG.sum(),(m.genF&m.genG).sum())
    print('triple. both polarities per seed. last column median height')
    cols='common old fBranch gBranch f g joint'.split()
    print('omit position',*cols,'height')
    for (k,j),m in y.groupby(['omit','position']):
        assert m.polarity.sum()==n
        print(k,j,count(m.groupby('seed')[cols].min()),'%.8g'%m.height.median())
    for j,m in y.groupby('position'):
        print('all',j,count(m.groupby('seed')[cols].min()))
    print('transfer from d0. counts ordered d=0..32')
    for c in ['common','f','g','joint']:
        print(c,*z.groupby('d')[c].sum().to_list())
    print('joint at 0,1,4',byseed(z[z.d.isin([0,1,4])]).sum())
    print('max errZ errUpdate errGain',*x[['errZ','errUpdate','errGain']].max())
    both=pd.concat([x,y])
    print('max peak, worst, seeds worst>=2, bad',both.peak.max(),both.worst.max(),
          (both.groupby('seed').worst.max()>=2).sum(),both.bad.sum())
m=p[(p.arm=='R')&(p.case=='d8')]
before=m.common&m.read&m.learn
after=m.cutOK&m.cutF&m.cutG
assert before.eq(m.back).all()
print('R d8 common call ablation. same normal read+learn test before and after')
print('before cutOK cutF cutG after lost gained restored',before.sum(),m.cutOK.sum(),m.cutF.sum(),
      m.cutG.sum(),after.sum(),(before&(1-after)).sum(),((1-before)&after).sum(),m.back.sum())
print('d8 joint subset, cut success',m.joint.sum(),(m.joint&after).sum())
