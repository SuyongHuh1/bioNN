"""Follow-up: extend the frozen runner in its temporary build only."""
from pathlib import Path
import run, sys
import numpy as np
import pandas as pd

base=run.build
run.stages['repeat']=(1844101,256)
run.arms+='WP'

def extended(b,headers):
    cell=run.check(run.here/'cell.hpp','e27c8e635b559a51fda5f426441953e2897a2f801ac27c5818ac21c86930cd76')
    task=run.check(run.here/'modes.cpp','56e1cb30c979c79bd929dc7b51682ac0b990a99b06f103b68f920de3dffcf9a6')
    cell=run.change(cell,"D=='S'||D=='T'","D=='S'||D=='T'||D=='P'")
    cell=run.change(cell,"D!='K'&&v==0","D!='K'&&D!='P'&&v==0")
    cell=run.change(cell,"D=='T'&&j%4==3","(D=='T'||D=='P')&&j%4==3")
    cell=run.change(cell,"case 'T':return", """case 'P':return advanceImpl<'P'>(z,z,u,strength);
    case 'W':
    case 'T':return""")
    task=run.change(task,"arm=design=='U'?", "arm=(design=='U'||design=='W')?")
    task=run.change(task,"if(design=='A'){","if(design=='A'||design=='T'){")
    task=run.change(task,"bad||design!='A'?","bad||(design!='A'&&design!='T')?")
    (b/'cell.hpp').write_text(cell)
    (b/'modes.cpp').write_text(task)
    base(b,headers)

def report(folder):
    folder=Path(folder)
    p=pd.read_csv(folder/'repeat-pair.csv')
    t=pd.read_csv(folder/'repeat-tri.csv')
    n=256
    for z,keys,levels in [(p,['task','d'],99),(t,['omit','position','polarity'],24)]:
        assert sorted(z.seed.unique())==list(range(1844101,1844357))
        assert set(z.arm)==set(run.arms) and len(z)==n*levels*len(run.arms)
        assert np.isfinite(z.select_dtypes('number')).all().all()
        assert not z.duplicated(['arm','seed',*keys]).any()
        assert z.groupby(['arm','seed']).size().eq(levels).all()
        assert z[z.bad==1].joint.sum()==0
    assert p.joint.eq(p.common&p.old&p.f&p.g&p.keep).all()
    assert p.strict.eq(p.joint&p.swapF&p.eraseF&p.swapG&p.clearHits.eq(0)).all()
    assert t.joint.eq(t.common&t.old&t.f&t.g).all()
    assert (p[(p.arm=='R')&(p.task=='AB')].groupby('seed').joint.sum()<=18).all()
    ix=np.random.default_rng(1844000).integers(0,n,(20000,n))
    def boot(v,q=.025):
        return np.quantile(v[ix].mean(axis=1),[q,1-q])
    def wilson(v):
        q=v.mean()
        z=1.959963984540054
        return (q+z*z/(2*n)+np.array([-1,1])*z*np.sqrt(q*(1-q)/n+z*z/(4*n*n)))/(1+z*z/n)
    def fmt(v,ci):
        return '%.3f [%.3f, %.3f]'%(100*v.mean(),*(100*ci))
    v={}
    for a in run.arms:
        x=p[p.arm==a]
        y=t[t.arm==a]
        z=x[x.task=='AB']
        s=z[z.d.isin([7,8,9])]
        u=z[~z.d.isin([0,1,2,4])]
        m=y[y.position==1]
        assert [len(q)//n for q in [z,s,u,m]]==[33,3,29,8]
        avg=lambda f:f.groupby('seed').joint.mean().to_numpy()
        minimum=lambda f:f.groupby('seed').joint.min().to_numpy()
        v[a]=avg(u),minimum(s),minimum(m),avg(z)
        print('\n',a,'N',n,'percent and success counts')
        for i,name in enumerate(['unseen29','joint789','middle','uniform33']):
            r=v[a][i]
            print(a,name,fmt(r,boot(r) if i in [0,3] else wilson(r)),round(r.sum()*[29,1,1,33][i]))
        print('d=0..32 joint',*z.groupby('d').joint.sum())
        print('seen pooled, all 33',z[z.d.isin([0,1,2,4])].joint.sum(),minimum(z).sum())
        for k,g in x.groupby('task'):
            h=g[g.d.isin([7,8,9])]
            print(k,'789',*[f'{col}={h.groupby("seed")[col].min().sum()}' for col in
                   'common old f g swapF eraseF swapG keep one joint strict'.split()],
                  'unseen29 %.3f'% (100*avg(g[~g.d.isin([0,1,2,4])]).mean()))
        print('both tails 789',minimum(x[(x.task!='AB')&x.d.isin([7,8,9])]).sum())
        for omit,g in y.groupby('omit'):
            print(omit,*[minimum(g[g.position==j]).sum() for j in range(3)])
        if a in 'AT':
            for key in ['cutOrder','cutCommon','pulse']:
                pre=minimum(s)
                post=s.assign(hit=(s[key]==1).astype(int)).groupby('seed').hit.min().to_numpy()
                print(key,'789 post lost gained',post.sum(),(pre*(1-post)).sum(),((1-pre)*post).sum())
        b=pd.concat([x[x.d==0],y])
        valid=z[(z.d==0)&(z.bad==0)]
        print('max voltage, worst, seeds worst>=2, failed tasks, failed seeds, AB mean active edges',
              b.peak.max(),b.worst.max(),(b.groupby('seed').worst.max()>=2).sum(),
              b.bad.sum(),b[b.bad==1].seed.nunique(),(valid.used/valid.calls).mean())
    print('\nUnseen29, paired seed bootstrap. First seven family-corrected. Last two descriptive.')
    low=[]
    for a,b in [('T',k) for k in 'LRVKASP']+[('T','W'),('A','U')]:
        w=v[a][0]-v[b][0]
        ci=boot(w,.05/14 if b in 'LRVKASP' else .025)
        low.append(ci[0])
        print(a+'-'+b,fmt(w,ci),'wins losses',(w>0).sum(),(w<0).sum())
    flags=[min(low[:7])>0,wilson(v['T'][1])[0]>=.80,wilson(v['T'][2])[0]>=.80,boot(v['T'][3])[0]>18/33]
    print('T superiority, joint789, middle, above 18/33, all',*map(bool,flags),all(flags))

if __name__=='__main__':
    if sys.argv[1]=='report':
        report(sys.argv[2])
    else:
        assert sys.argv[1]=='repeat'
        run.build=extended
        run.main()
