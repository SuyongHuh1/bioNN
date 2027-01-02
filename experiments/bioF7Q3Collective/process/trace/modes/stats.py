"""One paired unit per seed. Regenerate all main tables from private CSV."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys
from run import arms,stages,cols

dest,stage=Path(sys.argv[1]),sys.argv[2]
start,n=stages[stage]
def read(k,keys,m):
    x=pd.read_csv(dest/(stage+'-'+k+'.csv'))
    assert x.columns.tolist()==cols[k].split(',')
    assert np.isfinite(x.select_dtypes('number')).all().all()
    assert not x.duplicated(['arm','seed',*keys]).any()
    assert sorted(x.seed.unique())==list(range(start,start+n)) and set(x.arm)==set(arms)
    assert len(x)==len(arms)*n*m and x.groupby(['arm','seed']).size().eq(m).all()
    return x
p=read('pair',['task','d'],99)
t=read('tri',['omit','position','polarity'],24)
assert set(p.task)=={'AB','tailA','tailB'} and set(p.d)==set(range(33))
assert p.joint.eq(p.common&p.old&p.f&p.g&p.keep).all()
assert p.strict.eq(p.joint&p.swapF&p.eraseF&p.swapG&p.clearHits.eq(0)).all()
assert t.joint.eq(t.common&t.old&t.f&t.g).all()
assert p[p.bad==1].joint.sum()+t[t.bad==1].joint.sum()==0
assert p[p.bad==0].clearHits.isin([0,1]).all()
assert (p[(p.arm=='R')&(p.task=='AB')].groupby('seed').joint.sum()<=18).all()
seen=[0,1,2,4]
target=[7,8,9]
rng=np.random.default_rng(1842000)
ix=rng.integers(0,n,(20000,n))
def boot(v,q=.025):
    return np.quantile(v[ix].mean(axis=1),[q,1-q])
def wilson(v):
    z=1.959963984540054
    q=v.mean()
    d=z*np.sqrt(q*(1-q)/n+z*z/(4*n*n))
    return (q+z*z/(2*n)+np.array([-d,d]))/(1+z*z/n)
def metric(v,ci):
    return '%.3f [%.3f, %.3f]'%(100*v.mean(),*(100*ci))
def vector(f,key='joint',avg=False,rows=None):
    g=f.groupby('seed')[key]
    assert g.size().index.tolist()==list(range(start,start+n))
    if rows:assert g.size().eq(rows).all()
    return (g.mean() if avg else g.min()).to_numpy()
def endpoints(a):
    z=p[(p.arm==a)&(p.task=='AB')]
    return [vector(z[~z.d.isin(seen)],avg=True,rows=29),
            vector(z[z.d.isin(target)],rows=3),
            vector(t[(t.arm==a)&(t.position==1)],rows=8),
            vector(z,avg=True,rows=33)]
v={a:endpoints(a) for a in arms}
print('N',n,'percent. Seed bootstrap 95% for means, Wilson 95% for successes')
for a in arms:
    for k,name in enumerate(['unseen29','joint789','middle','uniform33']):
        u=v[a][k]
        print(a,name,metric(u,boot(u) if k in (0,3) else wilson(u)),
              'count',round(u.sum()*[29,1,1,33][k]))
print('A minus arm, unseen29. Paired percentage points. Six intervals, tail .05/12')
lower=[]
for a in 'LRVKST':
    w=v['A'][0]-v[a][0]
    ci=boot(w,.05/12)
    print(a,metric(w,ci),'wins losses',int((w>0).sum()),int((w<0).sum()))
    lower.append(ci[0])
w=v['A'][0]-v['U'][0]
print('descriptive A minus U',metric(w,boot(w)))
ok=[min(lower)>0,wilson(v['A'][1])[0]>=.80,wilson(v['A'][2])[0]>=.80,boot(v['A'][3])[0]>18/33]
print('A superiority, joint789, middle, exceed 18/33, integrated',*map(bool,ok),all(ok))
for a in arms:
    x=p[p.arm==a]
    y=t[t.arm==a]
    z=x[x.task=='AB']
    print('\n',a,'counts per length d=0..32')
    for c in ['common','f','g','joint','strict','one']:
        print(c,*z.groupby('d')[c].sum().tolist())
    print('seen four pooled',z[z.d.isin(seen)].joint.sum(),'/',4*n,'all 33',vector(z).sum())
    for task,m in x.groupby('task'):
        s=m[m.d.isin(target)]
        print(task,'7+8+9 all',
              *[f'{c}={vector(s,c).sum()}' for c in 'common old f g swapF eraseF swapG keep one joint strict'.split()],
              'unseen29 mean %.3f%%'%(100*m[~m.d.isin(seen)].joint.mean()))
    print('both tails 789',vector(x[(x.task!='AB')&x.d.isin(target)],rows=6).sum())
    print('triple successes, both polarities: left middle right')
    for omit,m in y.groupby('omit'):
        print(omit,*[vector(m[m.position==k],rows=2).sum() for k in range(3)])
    both=pd.concat([x[x.d==0],y])
    print('max voltage, worst, seeds worst>=2, failed tasks, failed seeds',
          both.peak.max(),both.worst.max(),(both.groupby('seed').worst.max()>=2).sum(),
          both.bad.sum(),both[both.bad==1].seed.nunique())
    good=z[(z.d==0)&(z.bad==0)]
    if len(good):
        print('AB mean used edges/call at training %.5f, n=%d'%((good.used/good.calls).mean(),len(good)))
    if a=='A':
        for d in [0,1,2,3,4,5,6,7,8,9,12,16,24,32]:
            m=z[z.d==d]
            print('d',d,'joint cutOrder cutCommon pulse, clear hits=1, median norm df dg',
                  *m[['joint','cutOrder','cutCommon','pulse']].sum(),m.clearHits.eq(1).sum(),
                  *m[m.bad==0][['norm','df','dg']].median().round(6))
        s=z[z.d.isin(target)]
        for k in ['cutOrder','cutCommon','pulse']:
            pre=vector(s)
            post=vector(s.assign(value=(s[k]==1).astype(int)),'value')
            print('789',k,'post, lost, gained',post.sum(),(pre*(1-post)).sum(),(post*(1-pre)).sum())
