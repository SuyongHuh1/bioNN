"""Per-seed preregistered tests plus separate behavior and perturbation diagnostics."""
from run import stages,cols,Path,sys
import numpy as np
import pandas as pd
root,stage=Path(sys.argv[1]),sys.argv[2]
start,n=stages[stage]
def read(tag):
    x=pd.read_csv(root/(stage+'-'+tag+'.csv'))
    assert list(x)==cols[tag].split(',') and np.isfinite(x.select_dtypes('number')).all().all()
    return x
f=read('f')
g=read('g')
failed=set(read('failure').seed)
seeds=pd.Index(range(start,start+n))
for x,count,k in [(f,260,7),(g,96,9)]:
    assert set(x.seed)==set(seeds)-failed and failed<=set(seeds)
    assert x.groupby(['seed','cell']).size().eq(count).all()
    assert set(x.cell)=={'T','P'} and not x.duplicated(list(x)[:k]).any()
    x['mode']=x.kind.str.rstrip('01')
assert g.need.eq(1).all() and g.clampOK.eq(1).all() and g.balancedPath.eq(1).all()
assert (g.y0+g.y1).eq(1).all()
assert (g.write-g.post*np.sqrt(2)/32).abs().max()<2.01e-7
assert not g[g.cell=='T'][['post','write','forcedDiff','bDiff']].to_numpy().any()
assert g.full.le(g.correct).all() and g.bFull.le(g.bRight).all()
assert (f.okpath==np.where(f.d<=3,14,6)).all()
singles=['N','A','B']
pairs=['AA','AB','BA','BB']
assert (f['first']>=f[singles+pairs].clip(lower=0).sum(axis=1)).all()
ix=np.random.default_rng(1871000).integers(0,n,(20000,n))
def pct(v):return ' '.join('%.4f'%x for x in np.atleast_1d(v)*100)
def wilson(p):
    z=1.959963984540054
    return (p+z*z/(2*n)+np.array([-1,1])*z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
def ci(d,tail=.025):
    return np.quantile(d[ix].mean(axis=1),[tail,1-tail])
def byseed(t,c,how='min'):
    return t.groupby('seed')[c].agg(how).reindex(seeds,fill_value=0).astype(float).to_numpy()
def summary(t,c,how='min',tail=.025):
    l,p=(byseed(t[t.cell==u],c,how) for u in ['T','P'])
    d=p-l
    q=ci(d,tail)
    print(c,'T P',int(l.sum()),int(p.sum()),'P pct Wilson',pct(np.r_[p.mean(),wilson(p.mean())]),
          'delta pp CI',pct(np.r_[d.mean(),q]),'gain loss',(d>0).sum(),(d<0).sum())
    if tail==.0125:print('pass',bool(wilson(p.mean())[0]>=.8 and q[0]>0))
g['physical']=g.post.gt(1e-6)&g.write.gt(1e-6)
g['function']=g.fOK.eq(1)&g.full.eq(1)
g['balanced']=g.fOK.eq(1)&g.bFull.eq(1)
g['signed']=g.correct-g.wrong
g['bSigned']=g.bRight-g.bWrong
print('N',n,'failures',len(failed),'all counts include both starts, phases, h and d as applicable')
q=g[g['mode']=='flip']
assert q.groupby(['seed','cell']).size().eq(32).all()
for c in ['physical','function','balanced']:
    summary(q,c,tail=.0125 if c!='balanced' else .025)
for mode in ['flip','order']:
    t=g[g['mode']==mode]
    print('\nG',mode,'opposite targets. Conditions repeat within seed.')
    if mode=='order':
        for c in ['physical','function','balanced']:summary(t,c)
    for name,u in t.groupby('cell',sort=False):
        print(name,'clamp n',len(u),'post write over eps',u.physical.sum(),'first step / post / write min median max')
        for c in ['postStep','post','write']:
            print(c,*np.round(u[c].quantile([0,.5,1]).values,10))
        print('active mean',round(u.active.mean(),4),'G changes correct opposite full joint | balanced analog',
              *u[['forcedDiff','correct','wrong','full','function','bDiff','bRight','bWrong','bFull','balanced']].sum())
        a=u[u.fixed==0]
        e=a[a.nativeEq==1]
        print('unclamped rows, both G right, equal F subset, equal F write>eps, equal F G change, equal F both right',
              len(a),a.nativeRight.sum(),len(e),e.nativeW.gt(1e-6).sum(),e.nativeG.sum(),e.nativeRight.sum())
        print('joint actual F and G correct under native outputs',((a.nativeRight==1)&(a.fOK==1)).sum())
        if name=='P':
            for c in ['signed','bSigned','scoreGap','bGap']:
                d=byseed(u,c,'mean')
                print(c,'mean unadjusted seed CI',*np.round(np.r_[d.mean(),ci(d)],9))
            for j,v in u.groupby('phase'):
                print('phase',j,'clamps changed right wrong',len(v),*v[['forcedDiff','correct','wrong']].sum())
print('\nF. All short queries use d=0,3. Long requires d=7,8,9. Joint requires preserved singles and all omitted queries.')
f['single']=f[singles].sum(axis=1)
f['old']=f.single==6
for mode in ['flip','set','order']:
    print('\n',mode)
    u=f[f['mode']==mode]
    solo=u[u.omit==-1]
    a=solo[solo.d<=3].copy()
    a['short']=a.old
    b=solo[solo.d>3].copy()
    b['long']=b.old
    summary(a,'short')
    summary(b,'long')
    t=u[u.omit>=0].copy()
    if mode=='order':t=t[t.omit.isin([1,2])].copy()
    assert t.groupby(['seed','cell']).size().eq(8*(2 if mode=='order' else 4)*(1+(mode!='flip'))).all()
    t['out']=t[pairs].to_numpy()[np.arange(len(t)),t.omit.to_numpy()]
    t['rest']=t[pairs].sum(axis=1)-t.out
    t['held']=t.out.eq(2)
    t['joint']=t.held&t.old
    summary(t,'held')
    summary(t,'joint')
    for query,col,den in [(a,'single',6),(b,'single',6),(t,'single',6),(t,'out',2),(t,'rest',6)]:
        l,p=(byseed(query[query.cell==cell],col,'mean')/den for cell in ['T','P'])
        print('slot',col,'T P delta pp CI',pct(np.r_[l.mean(),p.mean(),(p-l).mean(),ci(p-l)]))
for u,x in f.groupby('cell'):
    print(u,'peak/worst',x.peak.max(),x.worst.max())
k=list(f.columns[:7]);k.remove('cell')
a=f[f.cell=='T'].set_index(k)[singles+pairs].sort_index()
b=f[f.cell=='P'].set_index(k)[singles+pairs].sort_index()
assert a.index.equals(b.index)
print('rows with any differing F success counts',a.ne(b).any(axis=1).sum(),len(a))
print('No F difference is inferred solely from a tie in aggregated success counts.')
