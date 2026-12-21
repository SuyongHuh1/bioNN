from pathlib import Path
from io import StringIO
import pandas as pd
import numpy as np
files=sorted(Path('raw').glob('*.csv'))
assert len(files)==256 and not any(f.stat().st_size for f in Path('raw').glob('*.err'))
rows={t:StringIO() for t in 'SER'}
for f in files:
    for line in open(f):rows[line[0]].write(line[2:])
key=['seed','type','rev']
def table(t,fields):
    rows[t].seek(0)
    return pd.read_csv(rows[t],names=key+fields.split())
s=table('S','A B wa edits step r0 r1')
e=table('E','k h step r q a b')
metrics='joint loss dJ gain worse changed originalJoint raster spike corrected netPlus netMinus singleton'.split()
x=table('R','h pos method edges checks mass a b first '+' '.join(metrics))
assert set(s.seed)==set(range(30000,30256)) and set(s.type)=={0,5} and set(s.rev)=={0,1}
assert len(s)==1024 and not s.duplicated(key).any() and s.edits.max()==8
assert len(e)==2*s.edits.sum()
s['eligible']=s.A.map(int.bit_count)>=3
s['pair']=(s.r0>=0)&(s.r1>=0)
assert (s.loc[s.pair,'edits']==8).all() and (s.loc[~s.eligible,'edits']==0).all()
assert set(x.method)==set(range(7)) and set(x.h)==set(x.pos)=={0,1}
assert len(x)==s.pair.sum()*28 and not x.duplicated(key+['h','pos','method']).any()
assert len(x.merge(s[s.pair],on=key))==len(x)
units=key+['h','pos']
assert (x.groupby(units)[['edges','checks','a','b','first']].nunique()==1).all().all()
assert np.allclose(x[x.method==1].mass,x[x.method==6].mass)
for c in metrics:
    if c!='dJ':
        assert x[c].between(-1e-8,1+1e-8).all()
        x[c]*=100
assert (x.joint<=x.gain+1e-8).all() and (x.loss<=x.changed+1e-8).all()
assert (x.changed<=x.raster+1e-8).all() and (x.raster<=x.spike+1e-8).all()
assert np.allclose(x.originalJoint,x.joint*(x['first']==0))
def save(d,name,show=False):
    d.to_csv(name+'.csv',mode='x')
    if show:print(d.round(4).to_string())
print('eligible, reached, included, seeds:',s.eligible.sum(),(s.edits==8).sum(),s.pair.sum(),x.seed.nunique())
print('total, fully checked candidates:',x[x.method==0][['edges','checks']].sum().tolist())
print('fallbacks per method:',(x.mass==0).groupby(x.method).sum().to_dict(),'of',len(x)//7)
a=x.groupby(['seed','method'])[metrics].mean()
save(a.groupby(level='method').mean(),'summary',True)
save(a,'seeds')
for col in ['pos','h','type']:
    save(x.groupby(['seed',col,'method'])[metrics].mean().groupby(level=[col,'method']).mean(),col)
t=[]
for v,w in [(1,0),(2,0),(3,0),(4,0),(5,1),(1,6)]:
    for c in ['joint','loss','dJ']:
        z=a[c].unstack()
        d=z[v]-z[w];m=d.mean();r=3.1*d.sem()
        t.append([v,w,c,len(d),(abs(d)>1e-10).sum(),m,m-r,m+r])
save(pd.DataFrame(t,columns='method reference metric seeds nonzero mean low high'.split()).set_index(['method','reference','metric']),'contrasts',True)
absJ=a.dJ.unstack()
save(pd.DataFrame({'mean':absJ.mean(),'low':absJ.mean()-3.1*absJ.sem(),'high':absJ.mean()+3.1*absJ.sem()}),'absoluteJ',True)
print('paths with original A intact:',(x[x.method==0].groupby(key+['h'])['first'].first()==0).sum(),'of',len(x)//14)
