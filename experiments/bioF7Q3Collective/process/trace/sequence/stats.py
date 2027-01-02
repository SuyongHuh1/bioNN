"""Registered matched scoring and descriptive diagnostics. Units are seeds."""
import sys
import pandas as pd
import numpy as np
from run import stages,word,columns,Path
root,stage=Path(sys.argv[1]),sys.argv[2]
start,n=stages[stage]
def table(k):
    t=pd.read_csv(root/(stage+'-'+k+'.csv'))
    assert list(t)==columns[k].split(',')
    assert np.isfinite(t.select_dtypes('number')).all().all()
    return t
x=table('trial')
c=table('causal')
fail=set(table('failure').seed)
seeds=pd.Index(range(start,start+n))
for t,size in [(x,400),(c,160)]:
    assert set(t.seed)==set(seeds)-fail and fail<=set(seeds)
    assert t.groupby('seed').size().eq(size).all()
    assert not t.duplicated(list(t)[:7]).any()
    assert set(t.d)=={0,3} and set(t.phase)=={1,2} and set(t.start)=={0,1}
    assert set(t.kind)=={'flip','set0','set1','order0','order1'}
    assert (t.arm.isin(['solo','all'])==t.omit.eq(-1)).all()
    assert t.omit.between(-1,3).all()
    t['mode']=t.kind.str.rstrip('01')
assert (x[word].sum(axis=1)<=x.branch).all()
assert x[word].isin([0,1,2]).all().all()
assert c.worldFixed.eq(4).all() and c[c.need==1].erased.eq(0).all()
assert (c.postDiff==c.writeDiff).all()
pair=word[3:7]
singles=word[:3]
triples=word[7:]
print('n',n,'failed',len(fail),'peak/worst',x.peak.max(),x.worst.max(),
      'branch count - complete paths',int((x.branch-x[word].sum(axis=1)).sum()))
boot=np.random.default_rng(1861000).integers(0,n,(20000,n))
def interval(p):
    z=1.959963984540054
    return (p+z*z/(2*n)+np.array([-1,1])*z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
def grouped(t):
    return t.groupby('seed').min().reindex(seeds,fill_value=False).astype(int)
def val(a):
    return ' '.join('%.3f'%v for v in np.atleast_1d(a)*100)
def folds(t,arm):
    # Compare single-only and complete training at the same queries as the
    # four physical omissions. Duplicated rows for those arms never add seeds.
    a=t[t.arm==arm]
    if arm in ['solo','all']:
        a=pd.concat([a.assign(omit=i) for i in range(4)],ignore_index=True)
    q=a[pair].to_numpy()
    j=a.omit.to_numpy()
    used=np.arange(4)!=j[:,None]
    a=a.copy()
    a['out']=q[~used]
    a['seen']=q[used].reshape(-1,3).sum(axis=1)
    a['one']=a[singles].sum(axis=1)
    a['three']=a[triples].sum(axis=1)
    a['old']=a.one==6
    a['novel']=a.out==2
    a['trained']=a.seen==6
    a['joint']=a.old&a.novel
    a['known']=a.old&a.trained
    a['all7']=a.known&a.novel
    a['all3']=a.three==16
    return a
flags=['old','novel','joint','trained','known','all7','all3']
for mode in ['flip','set','order']:
    t=x[x['mode']==mode]
    print('\n',mode,'primary folds',('AB BA' if mode=='order' else 'AA AB BA BB'))
    print('arm 1only held joint rest rest+1 all7 all3 | %single held rest triple')
    scores={}
    for arm in ['solo','all','shuffle','hold']:
        a=folds(t,arm)
        if mode=='order':a=a[a.omit.isin([1,2])]
        assert a.groupby('seed').size().eq(8*(1+(mode!='flip'))*(2 if mode=='order' else 4)).all()
        g=grouped(a[['seed']+flags])
        scores[arm]=g.joint.to_numpy()
        print(arm,*g.sum(),'|',val(a[['one','out','seen','three']].sum().to_numpy()/
            ((n/(n-len(fail)))*len(a)*np.array([6,2,6,16]))))
    m=scores['hold'].mean()
    ci=interval(m)
    print('hold pct and Wilson',val(np.r_[m,ci]))
    passed=ci[0]>=.80
    for arm in ['solo','shuffle']:
        diff=scores['hold']-scores[arm]
        q=.05/12
        di=np.quantile(diff[boot].mean(axis=1),[q,1-q])
        print('hold -',arm,'pp and paired CI',val(np.r_[diff.mean(),di]))
        passed=passed and di[0]>0
    print('passes',bool(passed))
    print('hold by omission: old held joint rest known all7 all3 | held % solo shuffle hold all')
    for j,w in enumerate(pair):
        rates=[]
        for arm in ['solo','shuffle','hold','all']:
            a=folds(t,arm)
            r=a[a.omit==j]
            rates.append(r.out.mean()/2*(n-len(fail))/n)
            if arm=='hold':s=grouped(r[['seed']+flags]).sum()
        print(w,*s,'|',val(rates))
    a=folds(t,'hold')
    if mode=='order':a=a[a.omit.isin([1,2])]
    print('hold single held rest % by length and phase')
    for key in ['d','phase']:
        for j,r in a.groupby(key):
            print(key,j,val(r[['one','out','seen']].mean().to_numpy()/[6,2,6]))
    print('hold phase1+2 paired mean held % point differences, unadjusted descriptive intervals')
    for arm in ['solo','shuffle']:
        u=folds(t,arm)
        if mode=='order':u=u[u.omit.isin([1,2])]
        d=((a.groupby('seed').out.mean()-u.groupby('seed').out.mean())/2).reindex(seeds,fill_value=0).to_numpy()
        print('vs',arm,val(np.r_[d.mean(),np.quantile(d[boot].mean(axis=1),[.025,.975])]))
    if mode=='flip':
        for name,cols in [('same first pair',['AAA','AAB','BBA','BBB']),('opposite first pair',['ABA','ABB','BAA','BAB'])]:
            print('triple',name,'%',val(a[cols].mean().mean()/2))
    v=c[c['mode']==mode]
    if mode=='order':v=v[v.omit.isin([1,2])]
    req=v[v.need==1]
    print('equal M, need both histories: correct F / after replacing both traces by mean / eligible',
          req.fPair.sum(),req.erased.sum(),len(req))
    print('world pairs changed F/total; same forced F fixed G and writes checked',
          v.diffWorld.sum(),2*len(v),v.worldFixed.sum())
    print('opposite histories natural equal F: changed G, write, eligible, total',
          v.nativeG.sum(),v.nativeWrite.sum(),v.sameF.sum(),len(v))
    print('opposite histories fixed F: changed z, write, G, recovered h, correct rule, total; min/max write norm')
    print(*v[['postDiff','writeDiff','select','recover','correct']].sum(),2*len(v),v.low.min(),v.high.max())
print('Duplicated interventions across worlds or polarities are paired checks, not independent samples.')
