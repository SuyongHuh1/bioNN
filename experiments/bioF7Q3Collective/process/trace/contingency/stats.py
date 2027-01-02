"""Registered seed-level scores. Comparisons always match seed and first block."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from run import arms,stages,cols
root,stage=Path(sys.argv[1]),sys.argv[2]
start,n=stages[stage]
def read(k,keys,count):
    t=pd.read_csv(root/(stage+'-'+k+'.csv'))
    assert t.columns.tolist()==cols[k].split(',')
    assert len(t)==n*len(arms)*count
    assert set(t.arm)==set(arms) and sorted(t.seed.unique())==list(range(start,start+n))
    assert not t.duplicated(['arm','seed']+keys).any()
    assert t.groupby(['arm','seed']).size().eq(count).all()
    assert np.isfinite(t.select_dtypes('number')).all().all()
    return t
x=read('trial',['kind','start','phase','d'],192)
base=read('base',['d'],8)
assert set(x.d)=={0,1,2,4,3,7,8,9} and set(x.phase)=={1,2,3}
assert set(x.kind)=={'set0','set1','flip','stay'} and set(x.start)=={0,1}
x['f']=x.neutral+x.retain+x.change
assert (x.f==x.swap).all()
x['F']=(x.f==6)&(x.path==6)&(x.bad==0)
x['FG']=x.F&x.via.eq(6)
x['FD']=x.F&x.direct.eq(6)
x['D']=x.direct.eq(6)
x['V']=x.via.eq(6)
x['Z']=x.zDiff.eq(x.firstDiff)
x['B']=x.branch.eq(6)
x['mode']=x.kind.replace({'set0':'set','set1':'set'})
normal=x[x.phase!=3]
assert not normal[normal['mode']!='stay'].groupby(['arm','seed','kind','phase','d']).D.min().any()
rand=np.random.default_rng(1851000)
ix=rand.integers(0,n,(20000,n))
def interval(u):
    q=u.mean()
    z=1.959963984540054
    return (q+z*z/(2*n)+np.array([-1,1])*z*np.sqrt(q*(1-q)/n+z*z/(4*n*n)))/(1+z*z/n)
def sel(frame,mode,ctrl=False,ds=(0,3)):
    t=frame[(frame['mode']==mode)&frame.d.isin(ds)&(frame.phase!=(2 if ctrl else 3))]
    grouped=t.groupby('seed')
    assert grouped.size().eq(len(ds)*4*(1+(mode=='set'))).all() and len(grouped)==n
    return grouped[['F','FG','FD','V','D','B']].min().astype(int)
def fmt(u,ci):
    return '%.3f [%.3f, %.3f]'%(100*u.mean(),*(100*ci))
print('N',n,'Success requires both orientation orders, both phases, d=0 and 3, all six histories')
print('Set also requires both write values. Controls keep phase 1 and scramble phase 2.')
t=x[x.arm=='T']
for mode in ['flip','set']:
    g=sel(t,mode)
    c=sel(t,mode,True)
    for col in ['F','FG','FD']:
        u=g[col].to_numpy()
        d=u-c[col].to_numpy()
        w=interval(u)
        q=.05/12
        ci=np.quantile(d[ix].mean(axis=1),[q,1-q])
        print('T',mode,col,u.sum(),fmt(u,w),'control',c[col].sum(),'delta pp',fmt(d,ci),
              'pass',bool(w[0]>=.80 and ci[0]>0))
print('F, F+viaG, F+directG, viaG, directG, branch count by arm and mode at both lengths')
for a in arms:
    y=x[x.arm==a]
    b=base[base.arm==a]
    print('\n',a,'failed seeds, max |z| and worst update factor',b[b.bad==1].seed.nunique(),b.peak.max(),b.worst.max())
    f=b[b.d.isin([0,3])].groupby('seed')[['f','direct','via']].min()
    print('neutral pre F D V',*f.eq(2).sum())
    for k in ['stay','set','flip']:
        print(k,'main',*sel(y,k).sum(),'scrambled',*sel(y,k,True).sum())
    for mode in ['set','flip']:
        print(mode,'d F FG FD B; per-history % neutral retain change totalF viaG directG')
        for d in [0,1,2,4,3,7,8,9]:
            t=sel(y,mode,False,[d])
            s=y[(y['mode']==mode)&(y.d==d)&(y.phase!=3)]
            means=[s[c].mean()*100/denom for c,denom in zip(
                   ['neutral','retain','change','f','via','direct'],[2,2,2,6,6,6])]
            print(d,*t[['F','FG','FD','B']].sum(),*(round(u,3) for u in means))
        for phase in [1,2,3]:
            s=y[(y['mode']==mode)&y.d.isin([0,3])&(y.phase==phase)]
            z=s.groupby('seed')[['F','FG','D','B']].min()
            print(mode,'phase',phase,'F FG D B',*z.sum(),'F cell %',round(100*s.f.mean()/6,3),
                  'outputDiff,postDiff,writeDiff / total',s.firstDiff.sum(),s.zDiff.sum(),s.writeDiff.sum(),4*len(s))
        s=y[(y['mode']==mode)&y.d.isin([0,3])&(y.phase!=3)]
        print('delta median max, contrast median, max first G update diff',
              *np.round([s.delta.median(),s.delta.max(),s.contrast.median(),s['update'].max()],8))
