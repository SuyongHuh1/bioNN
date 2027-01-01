import sys,hashlib
from pathlib import Path
from statistics import NormalDist
import numpy as np
import pandas as pd

n=256
z=NormalDist().inv_cdf(.975)
def weights(seed):
    rng=np.random.default_rng(seed)
    return np.array([np.bincount(idx,minlength=n) for idx in rng.integers(n,size=(10000,n))])/n

def wilson(p):
    return (p+z*z/2/n-z*np.sqrt(p*(1-p)/n+z*z/4/n**2))/(1+z*z/n)
def ci(w,x,binary=False):
    m=x.mean(axis=0)
    a,b=np.quantile(w@x,[.025,.975],axis=0)
    if binary:a=np.minimum(a,wilson(m));b=np.maximum(b,1-wilson(1-m))
    return m,a,b
def csv(x,f):
    x.to_csv(f,index=False,float_format='%.9g')
def digest(out,files):
    for name in files:
        print(hashlib.sha256((out/name).read_bytes()).hexdigest(),name,sep='  ')

def main(out):
    w=weights(20270112)
    keys=['arm','d','mode']
    for stage,start,N in [('dev',72001,4),('test',72101,n)]:
        data=pd.read_csv(out/(stage+'.csv'))
        assert len(data)==N*36 and np.isfinite(data.select_dtypes('number')).all().all()
        assert data.err.max()<1e-5 and data.ratioErr.max()<1e-5
        for _,g in data.groupby(keys):
            assert list(g.seed)==list(range(start,start+N))
        for selector in ('one','two'):
            assert (data[selector+'All']==data[selector+'RX']).all()
            assert (data[selector+'All']==data[selector+'WX']).all()
            assert not data[[selector+'RZ',selector+'WZ']].any().any()
    groups={k:g.set_index('seed') for k,g in data.groupby(keys)}
    csv(data.groupby(keys).mean(numeric_only=True).reset_index().drop(columns='seed'),out/'means.csv')
    cols='start transfer k1 k2 k3 k6 k16 oneAll oneSame oneOther twoAll twoSame twoOther'.split()
    rows=[]
    for (a,d,m),g in groups.items():
        control=groups[a,d,'C2']
        means,lo,hi=ci(w,g[cols].to_numpy(),True)
        dc,dl,dh=ci(w,g[cols].to_numpy()-control[cols].to_numpy())
        for i,k in enumerate(cols):
            rows.append([a,d,m,k,means[i],lo[i],hi[i],dc[i],dl[i],dh[i]])
        if m=='E2':
            # Removal is zero and exchanges are verified to match normal scores above.
            for kind in ['one','two']:
                idx=cols.index(kind+'All')
                print(a,d,kind,'pass',bool(min(lo[idx],lo[1])>=.9 and dl[idx]>0))
    csv(pd.DataFrame(rows,columns=keys+['metric','mean','low','high','minusC2','diffLow','diffHigh']),out/'intervals.csv')
    csv(data.query('arm=="L" and d<=1 and mode=="E2"')[['seed','d']+cols+['oneWX','oneRX','twoWX','twoRX']],out/'primary.csv')
    print('maximum transfer, ratio errors and ties:',data.err.max(),data.ratioErr.max(),data.ties.sum())
    print('positive overlap minimum',data['cos'].min())
    digest(out,['dev.csv','test.csv','means.csv','intervals.csv','primary.csv'])
if __name__=='__main__':main(Path(sys.argv[1]))
