"""Paired seed intervals and the preregistered gates. Keep whole failed worlds."""
from pathlib import Path
import sys, hashlib
from statistics import NormalDist
import numpy as np
import pandas as pd

out=Path(sys.argv[1])
rng=np.random.default_rng(20270111)
n=128
w=np.stack([np.bincount(i,minlength=n) for i in rng.integers(0,n,(10000,n))])/n
z=NormalDist().inv_cdf(.975)
def wilson(x):
    return (x+z*z/(2*n)-z*np.sqrt(x*(1-x)/n+z*z/(4*n*n)))/(1+z*z/n)

def save(d,file):
    d.to_csv(out/file,index=False,float_format="%.8g",lineterminator='\n')

def read(stage):
    data=pd.read_csv(out/(stage+'.csv'),keep_default_na=False)
    assert data.shape==({'dev':484,'old':2816,'test':15488}[stage],43)
    assert not data.duplicated(['arm','seed','d','prior','age']).any()
    assert not data.isna().any().any() and np.isfinite(data.drop(columns=['arm','prior'])).all().all()
    assert data.error.max()<2e-6
    assert not data[['ZF','ZI','ZR']].any().any()
    assert (data[['I','R','F','XI','XR','XF','PF','YF','priorG','hit','step']].abs()<=1+1e-9).all().all()
    start={'dev':70001,'old':69101,'test':70101}[stage]
    for (a,p,d,age),r in data.groupby(['arm','prior','d','age']):
        f=start+300*(p!='S')
        assert list(r.seed)==list(range(f,f+(4 if stage=='dev' else 128)))
        assert (p=='S' and d in [0,1,2,4,8]) or (p in ['N','A','B'] and d in [31,32])
        assert not age or (stage!='old' and a in 'OL')
    if stage!='old':
        assert set(data.arm)==set("ODKLFSCHZ")
        assert (data.loc[data.arm=='Z',['F','I','R']]==0).all().all()
        assert (data.loc[data.arm=='S','direct']==0).all()
    return data

read('dev')
old=read('old');data=read('test')
grp=['arm','prior','d','age']
for stage,frame in [('old',old),('test',data)]:
    save(frame.groupby(grp,sort=False).mean(numeric_only=True).drop(columns='seed').reset_index(),stage+'-means.csv')
    units=frame.query('age==0 and arm in ["O","L","S"]')
    for a,r in units.groupby('arm'):
        # Compact per-seed counts. Long F denominator 8, I/R denominator 7.
        d=r[['seed','prior','d','all20','F','XF','I','XI','R','XR']].copy()
        for k in ('F','XF','I','XI','R','XR'):
            d[k]=np.rint(d[k]*np.where(d.prior=='S',1,8 if 'F' in k else 7)).astype(int)
        save(d,stage+'-'+a+'.csv')

def evaluate(data,arms,prefix=''):
    groups={k:r.set_index('seed') for k,r in data.groupby(grp,sort=False)}
    def ci(cols,binary=False):
        x=np.column_stack(cols)
        vals=x.mean(axis=0)
        lo,hi=np.quantile(w@x,[.025,.975],axis=0)
        if binary:
            lo[:2]=np.minimum(lo[:2],wilson(vals[:2]))
            hi[:2]=np.maximum(hi[:2],1-wilson(1-vals[:2]))
        return vals,lo,hi

    results=[]
    bases=[]
    for (a,p,d,age),r in groups.items():
        row=[a,p,d,age]
        ref=groups['O',p,d,age]
        assert np.array_equal(ref.index,r.index)
        base=r.all20.to_numpy()
        bases.append(row+[base.mean(),min(wilson(base.mean()),np.quantile(w@base,.025)),
                          r.error.max(),r.maxFactor.max(),int((r.trainOK==0).sum())])
        for k in ('F' if d==31 else 'FIR'):
            x=r[k]
            y=r['X'+k]
            delta=x-r['Z'+k]
            measures=[x,y,delta,x-ref[k]]
            longF=p!='S' and k=='F'
            if longF:measures.extend([x-r.PF,x-r.YF])
            mu,lo,hi=ci(measures,p=='S')
            passed=lo[0]>=.9 and lo[1]>=.9 and lo[2]>0 and lo[3]>=-.05 and all(lo[4:]>0)
            results.append(row+[k,mu[0],lo[0],hi[0],mu[1],lo[1],lo[2],mu[3],lo[3],hi[3],
                                lo[4] if longF else None,lo[5] if longF else None,int(passed)])
    gates=pd.DataFrame(results,columns=grp+['test','mean','low','high','swap','swapLow','cutDiffLow',
                           'deltaO','lowDeltaO','highDeltaO','lowMinusP','lowMinusY','pass'])
    bases=pd.DataFrame(bases,columns=grp+['all20','lower20','maxErr','maxFactor','badTrain'])
    save(gates,prefix+'gates.csv');save(bases,prefix+'base.csv')
    for a in arms:
        b=bases.query('arm==@a and prior=="S" and d<=1 and age==0')
        g=gates.query('arm==@a and age==0')
        s=g.query('prior=="S" and d<=1 and test!="I"')
        assert len(s)==4 and len(b)==2
        line=[a,'short',int(s['pass'].all() and b.lower20.min()>=.9)]
        for p in 'NAB':
            t=g.query('prior==@p and test!="I"')
            assert len(t)==3
            line.extend([p,int(t['pass'].all())])
        print(*line)
    print("Max first-update formula error",data.error.max())

evaluate(data,'ODKLFSCHZ')
names=['dev.csv','old.csv','test.csv','gates.csv','base.csv','old-means.csv','test-means.csv',
       'old-O.csv','old-L.csv','test-O.csv','test-L.csv','test-S.csv']
with (out/'hashes.txt').open('w') as f:
    for name in names:
        print(hashlib.sha256((out/name).read_bytes()).hexdigest(),name,sep='  ',file=f)

if (out/'control.csv').exists():
    extra=pd.read_csv(out/'control.csv')
    assert extra.shape==(5632,43) and not extra.isna().any().any()
    assert not extra.duplicated(['arm','seed','prior','d','age']).any()
    assert (extra.age==0).all() and set(extra.arm)==set('OLST')
    for (a,p,d),r in extra.groupby(grp[:-1]):
        start=71101+300*(p!='S')
        assert list(r.seed)==list(range(start,start+128))
    assert (extra.loc[extra.arm=='T','direct']==0).all()
    assert (extra.loc[extra.arm=='T','W0']==extra.loc[extra.arm=='T','Wrest']).all()
    evaluate(extra,'OLST','control-')
    save(extra.groupby(grp,sort=False).mean(numeric_only=True).drop(columns='seed').reset_index(),'control-means.csv')
    s=pd.read_csv(out/'six.csv')
    assert len(s)==384 and not s.duplicated(['seed','d']).any()
    for d,r in s.groupby('d'):
        assert len(r)==128 and (r['count']==(14 if d==32 else 2)).all()
        print('d',d,'positive other',r.positive_other.mean(),'max error',r.error.max(),
              'pass',r.error.max()<1e-5 and r.positive_other.mean()>=.9)
    with (out/'control-hashes.txt').open('w') as f:
        for name in ('control.csv','six.csv','control-base.csv','control-means.csv','control-gates.csv'):
            print(hashlib.sha256((out/name).read_bytes()).hexdigest(),name,sep='  ',file=f)
