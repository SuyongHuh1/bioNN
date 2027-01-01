"""Rebuild per-condition means and pointwise paired percentile intervals."""
import sys
import pandas as pd
import numpy as np

s=int(sys.argv[1])
dev='dev' in sys.argv
tag=('dev' if dev else 's')+str(s)
a=pd.read_csv(tag+'.csv')
base=43001+100*s
seeds=list(range(base-4,base) if dev else range(base,base+64))
assert sorted(a.seed.unique())==seeds and a.stage.eq(s).all()
keys=['hard','th','profile','arm','cap','d','L','n']
unit=keys+['seed']
assert not a.duplicated(unit+['i','snap']).any()
assert (a.n>a.i).all() and a.i.min()==0
assert (a[['a','b','c']].ge(0)&a[['a','b','c']].lt(a.active,axis=0)).all().all()
assert ((a.writes+a.reject)==1376*a.n).all()
assert (a.top<=a.seen).all() and (a.seen<=1376).all()
assert (a.late<=a.damage).all() and (a.damage<=3*a.ok).all()
assert (2*a.rel<=a.end).all() and (a.walk<=a.ok).all()
a['route0']=a.unique*(a.a==a.id)
a['route25']=a.unique*((a.b==a.id)&(a.c==a.id))
a['split']=a.used.gt(1).astype(int)
a['merge']=a.live*(1-a.unique)
a['indiv']=a.unique*a.walk
a['share']=a.top/1376
a['event']=a['auto']/6
a['taught']=a.teacher/6
a['out']=a.end/2
a['recovery']=a.damage/3
a['delayed']=a.late/3
rates='unique split merge share route0 route25 taught event rel out legacy walk reset ok recovery delayed'.split()
if s==3:
    k=unit[:-2]+['seed','i']
    initial=a.query('snap==0')
    assert (initial.n==initial.i+1).all() and not initial.duplicated(k).any()
    a=a.query('snap==1').merge(initial[k+['walk','rel','a','b','c']],on=k,
                               how='left',suffixes=('','_first'),validate='m:1')
    for col in ['walk','rel','a','b','c']:
        assert (a[col]==a[col+'_first'])[a.i==a.n-1].all()
    a['lost']=a.walk_first*(1-a.walk)
    a['old']=a.walk.where(a.i<3)
    a['new']=a.walk.where(a.i>=a.n-3)
    a['oldrel']=a.rel.where(a.i<3)
    a['newrel']=a.rel.where(a.i>=a.n-3)
    rates+='walk_first rel_first lost old new oldrel newrel'.split()
    assert len(initial)==38*12*len(seeds)
g=a.groupby(unit,sort=True)
assert (g.size()==g.n.first()).all() and (g.seen.sum()==g.writes.first()).all()
v=g[rates].mean()*100
v[['allWalk','joint','allRel']]=g[['walk','indiv','rel']].min()*100
v[['active','miss','reject','recycle','writes','changes','cmp']]=g[['active','miss','reject','recycle','writes','changes','cmp']].first()
assert v.notna().all().all()
assert len(v)==len(seeds)*{1:196,2:70,3:114}[s]
assert (v.groupby(level=keys).size()==len(seeds)).all()
v.groupby(level=keys).mean().to_csv(tag+'_means.csv',float_format='%.4f')
rng=np.random.default_rng(44101+s)
idx=rng.integers(len(seeds),size=(10000,len(seeds)))
def ci(x):
    x=np.asarray(x)
    lo,hi=np.percentile(x[idx].mean(axis=1),[2.5,97.5])
    return np.array([x.mean(),lo,hi])
def group(*k):
    y=v.loc[k]
    assert list(y.index)==seeds
    return y
with open(tag+'_ci.txt','w') as f:
    def line(label,col,x):
        m,l,h=ci(x)
        print(label,col,'%.4f %.4f %.4f'%(m,l,h),file=f)
        return l,h
    def compare(x,y,cols):
        for col in cols.split():
            line('left',col,x[col]);line('right',col,y[col])
            line('paired',col,x[col]-y[col])
    if s==1:
        for h in [1,0]:
            for t in [3,20]:
                print('hard',h,'threshold',t,'M-I',file=f)
                compare(group(h,t,'M','A',4,48,6,2),group(h,t,'I','A',4,48,6,2),
                        'joint unique allWalk event rel out route25 split merge')
    if s==2:
        for profile in ['M','I']:
            ref=group(0,20,profile,'A',6,48,6,6)
            for d,L in [(48,4),(48,5),(24,6),(12,6),(8,6),(4,6)]:
                print(profile,d,L,'vs 48 6',file=f)
                compare(group(0,20,profile,'A',6,d,L,6),ref,
                        'event rel out route25 recovery walk')
    if s==3:
        for profile in ['M','I']:
            def block(arm,cap):return group(0,20,profile,arm,cap,48,6,12)
            for arm,c,b,k in [('F',3,'H',3),('A',12,'A',3),('A',12,'O',12),('A',3,'N',3)]:
                print(profile,arm,c,'minus',b,k,file=f)
                compare(block(arm,c),block(b,k),'new old walk walk_first lost rel unique route25')
print(tag,len(a),'snapshot rows,',len(v),'seed groups validated')

