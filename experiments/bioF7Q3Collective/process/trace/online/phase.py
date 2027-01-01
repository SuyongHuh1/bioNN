import numpy as np
import pandas as pd
import sys
tag=sys.argv[1]
a=pd.read_csv(tag+'.csv')
ns=4 if tag=='pilot' else 64
base=43397 if ns==4 else 43401
assert sorted(a.seed.unique())==list(range(base,base+ns))
k=['L','offset','seed']
assert len(a)==ns*12*6*4 and not a.duplicated(k+['i','j']).any()
x=a.query('L==6').pivot(index=['seed','i','j'],columns='offset',values='slot')
assert (x[1]==x[0].groupby(level=[0,1]).shift(-1).fillna(x[0].groupby(level=[0,1]).transform('first'))).all()
z=a.groupby(k)[['route','rel']].mean()
z['both']=a.query('j==2 or j==5').groupby(k+['i']).rel.min().groupby(level=[0,1,2]).mean()
z*=100
print(z.groupby(level=[0,1]).mean().round(4).to_string())
r=np.random.default_rng(44444).integers(ns,size=(10000,ns))
for L in [6,4]:
    change=z.loc[L,1]-z.loc[L,0]
    if L==6:assert (change.route==0).all()
    for t in change:
        v=change[t].to_numpy()
        print(L,t,'shift minus original %.4f [%.4f, %.4f]'%(v.mean(),*np.percentile(v[r].mean(axis=1),[2.5,97.5])))
print((a.groupby(['L','offset','j'])[['route','rel']].mean()*100).round(4).to_string())
