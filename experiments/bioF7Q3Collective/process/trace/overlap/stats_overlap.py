"""Aggregate across permutations *inside* each paired seed."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'selective'))
from stats import weights,wilson,csv,digest

def interval(p):return max(0,wilson(p)),min(1,1-wilson(1-p))
def ci(w,a):return np.quantile(w@np.asarray(a),[.025,.975])
def main(b):
    for name,start,n in [('dev',78001,4),('test',78101,256)]:
        x=pd.read_csv(b/(name+'.csv'))
        assert len(x)==n*2016 and x.seed.unique().tolist()==list(range(start,start+n))
        assert np.isfinite(x.select_dtypes('number')).all().all()
        assert not x.duplicated(['seed','d','arm','chain','i','j','a','k']).any()
        assert (x.hit&x.keep).eq(0).all()
        assert x.ok.eq(x.ctrl*x.pre*(x.hit==x.goal)*(x.keep==(7^x.goal))).all()
        diag=x[x.diag==1]
        assert diag.err.max()<1e-5
        print(name,'stable diagnostic rows',len(diag),'max error',diag.err.max())
    x['top']=x.graph.eq(1+2*x.chain).astype(int)
    x['correctAfter']=x.post.eq(1+2*x.chain).astype(int)
    x['acquire']=(x.hit&np.left_shift(1,x.a)).gt(0).astype(int)
    x['all3z']=x.z.eq(3).astype(int)
    x['all3p']=x.p.eq(3).astype(int)
    # Direct and unrelated transfer have a matched source: only endpoints
    # for the chain and members 0/1 of the linked pair in the disjoint test.
    focus=np.where(x.chain,x.a!=1,x.a!=2).astype(bool)
    peer=np.where(x.chain,1,1-x.a)
    far=np.where(x.chain,2-x.a,2)
    for col,index,vals in [('direct',peer,x.hit),('spill',far,x.hit),('protected',far,x.keep)]:
        bit=np.left_shift(1,np.maximum(index,0))
        x[col]=np.where(focus,(vals&bit).gt(0).astype(int),np.nan)
    x['diff']=x.direct-x.spill
    x['endOK']=np.where(focus,x.ok,np.nan)
    x['restOK']=np.where(~focus,x.ok,np.nan)
    keys=['d','arm','chain','k']
    cols=['ctrl','pre','all3z','all3p','patterns','top','correctAfter','acquire','direct','spill','protected','diff','ok','endOK','restOK']
    groups=x.groupby(keys+['seed'])
    z=groups[cols].mean()
    z['recover']=groups.top.min()
    z['joint']=groups.ok.min()
    z['both']=z.joint*z.recover
    z=z.reset_index()
    assert not z.isna().any().any()
    W=weights(20270124)
    rows=[]
    for key,g in z.groupby(keys):
        assert len(g)==g.seed.nunique()==256
        q=dict(zip(keys,key))|g[cols+['recover','joint','both']].mean().to_dict()
        q['N']=int(g.joint.sum());q['lo'],q['hi']=interval(q['joint'])
        q['rlo'],q['rhi']=interval(q['recover'])
        q['dl'],q['dh']=ci(W,g['diff'])
        q['behavior']=int(q['joint']>=.8 and q['lo']>.7 and q['dl']>0)
        q['group']=int(q['recover']>=.8 and q['rlo']>.7)
        rows.append(q)
    csv(pd.DataFrame(rows),b/'means.csv')
    short=z.query('chain==1 and k==6')
    csv(short[['seed','d','arm','ctrl','pre','recover','direct','spill','joint']],b/'primary.csv')
    ds=[]
    for (d,k),u in z.query('chain==1').groupby(['d','k']):
        for metric in ['recover','joint','diff']:
            v=u.pivot(index='seed',columns='arm',values=metric)
            for c in ['same','lag','plain']:
                delta=v.prior-v[c]
                ds.append([d,k,metric,c,delta.mean(),*ci(W,delta)])
    csv(pd.DataFrame(ds,columns=['d','k','metric','priorMinus','gain','lo','hi']),b/'effects.csv')
    # Only for mechanistic diagnostics, no conditioning of primary rates.
    rows=[]
    e=x.query('arm=="prior" and chain==1 and a!=1')
    for (d,k),g in e.groupby(['d','k']):
        u=g.query('diag==1')
        assert len(u)>0
        positive=u.after.gt(0)
        bound=abs(u.mc+1)+abs(u.q)*abs(u.ma+1)+1.e-5
        rows.append([d,k,len(g),len(u),u.seed.nunique(),u.q.mean(),u.ma.mean(),u.mc.mean(),u.after.mean(),
                     positive.mean(),u.direct.mean(),u.spill.mean(),u.protected.mean(),u.err.max(),
                     ((2*u.q-1).abs()>bound).mean(),(positive!=u.spill).sum()])
    csv(pd.DataFrame(rows,columns='d k total stable seeds q ma mc after positive direct spill protect maxErr robustSign other'.split()),b/'mechanism.csv')
    print('roles per seed at k=6, chain',short.groupby(['arm','d']).joint.sum().to_dict())
    digest(b,['dev.csv','test.csv','means.csv','primary.csv','effects.csv','mechanism.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
