import pandas as pd
import numpy as np
from io import StringIO
from pathlib import Path
files=sorted(Path('raw').glob('*.csv'))
assert len(files)==256 and not any(f.stat().st_size for f in Path('raw').glob('*.err'))
rows={k:StringIO() for k in 'SEND'}
for f in files:
    for line in open(f):rows[line[0]].write(line[2:])
base=['seed','ty','rev']
def read(k,fields):
    rows[k].seek(0)
    return pd.read_csv(rows[k],names=base+fields.split())
s=read('S','A B wa edits step r0 r1')
e=read('E','ed h step r q a b')
n=read('N','n0 n1 n2 n3')
d=read('D','h pos mode draw first x wx tx y wy ty2 mm mz mp zm zz zp pm pz pp')
assert len(s)==1024 and set(s.seed)==set(range(31000,31256)) and set(s.ty)=={0,5} and set(s.rev)=={0,1}
assert not s.duplicated(base).any() and not d.duplicated(base+['h','pos','mode','draw']).any()
assert set(d.h)==set(d.pos)==set(d['mode'])=={0,1} and set(d.draw)==set(range(24))
assert len(e)==2*s.edits.sum() and (e.groupby(base+['ed'])[['step','r']].nunique()==1).all().all()
assert (d.x!=d.y).all() and (d.groupby(base).size()==192).all()
assert (d.groupby(base+['h'])[['zz','first']].nunique()==1).all().all()
ns=n[n[['n0','n1','n2','n3']].min(axis=1)>=2]
assert len(d.merge(ns,on=base))==len(d)==192*len(ns)
assert len(n)==sum((s.r0>=0)&(s.r1>=0))
d=d.merge(s,on=base,validate='many_to_one')
r=np.where(d.h==0,d.r0,d.r1)
assert ((d.zz.to_numpy()>>(4+r))&1==0).all()
assert (d.loc[d['first']==0,'zz']%16==d.loc[d['first']==0,'A']).all()
print('initial eligible reached both included seeds pairs:',len(s),sum(s.A.map(int.bit_count)>=3),sum(s.edits==8),len(n),len(ns),ns.seed.nunique(),len(d))
def save(x,name,show=False):
    x.to_csv(name+'.csv',mode='x')
    if show:print(x.round(5).to_string())
key=base+['mode']
bc=np.array([int(i).bit_count() for i in range(256)])
a=d.zz.to_numpy()%16;b=d.zz.to_numpy()//16
def values(z):
    z=np.asarray(z);da=bc[z%16]-bc[a];db=bc[z//16]-bc[b]
    joint=(z%16==a)&(db>0)
    return pd.DataFrame(dict(J=(da+db)*12.5,joint=100*joint,loss=100*(da<0),gain=100*(db>0),fix=100*((z>>(4+r))&1),original=100*(joint&(d['first'].values==0)),damage=100*(z%16!=a)))
L=values(d.mz);H=values(d.pz)
R=(L+H)/2
T=R+(H-L).mul(d.tx/2,axis=0)
O=R-(T-R)
assert np.allclose((O+T)/2,R)
flip=values(np.where(abs(d.wx)==1,d.pz,d.mz))
no=values(d.zz)
assert no.values.max()==0
metrics=list(T)
def grouped(tab):
    return pd.concat([d[key],tab],axis=1).groupby(key).mean().groupby(['seed','mode']).mean()
sets={'decrease':L,'increase':H,'random':R,'timing':T,'inverse':O,'holdTie':T.mul((d.tx!=0).astype(int),axis=0),'oldFlip':flip,'noChange':no}
summary=pd.concat({name:grouped(t).groupby('mode').mean() for name,t in sets.items()},names=['rule'])
save(summary,'summary',True)
tests=[]
def test(name,v):
    v=v.dropna()
    m=v.mean();ci=v.sem()*3
    tests.append([name,len(v),(abs(v)>1e-10).sum(),m,m-ci,m+ci])
delta=grouped(T-R)
for mode in (0,1):
    for c in ['J','joint','loss']:test(str(mode)+' '+c,delta.xs(mode,level='mode')[c])
test('P-U direction',delta.J.unstack()[1]-delta.J.unstack()[0])
valid=(d.tx!=0)&(L.J!=H.J)
correct=((H.J-L.J)*d.tx>0)
rate=d.loc[valid,key].copy()
rate['score']=correct[valid]*100-50
rates=rate.groupby(key).score.mean().groupby(['seed','mode']).mean()
for mode in (0,1):test(str(mode)+' accuracy-50',rates.xs(mode,level='mode'))
save(pd.DataFrame(tests,columns='test seeds nonzero mean low high'.split()).set_index('test'),'tests',True)
extra=pd.DataFrame({'equalJ':100*(L.J==H.J),'zeroTrace':100*(d.tx==0),'informative':100*valid,'bestJ':np.maximum(L.J,H.J),'oracleJ':np.maximum(0,np.maximum(L.J,H.J)),'bestJoint':np.maximum(L.joint,H.joint),'predictPlus':100*(d.tx>0)})
save(grouped(extra).groupby('mode').mean(),'ceiling',True)
print('informative counts',d[valid].groupby('mode').size().to_dict())
v=grouped(T).J.unstack()
save(pd.DataFrame({'mean':v.mean(),'low':v.mean()-3*v.sem(),'high':v.mean()+3*v.sem()}),'absolute',True)
for name,cat in [('weight',d.wx),('position',d.pos),('path',d.h),('wiring',d.ty)]:
    y=pd.concat([d[key],cat.rename('category'),T-R],axis=1)
    save(y.groupby(key+['category']).mean().groupby(['seed','mode','category']).mean().groupby(['mode','category']).mean(),name)
# Cross all four nonzero joint signs. Count occurrences, including repeated samples.
pairs=[]
for dx,dy,X,Y,Z in [(-1,-1,d.mz,d.zm,d.mm),(-1,1,d.mz,d.zp,d.mp),(1,-1,d.pz,d.zm,d.pm),(1,1,d.pz,d.zp,d.pp)]:
    u,v,w=values(X),values(Y),values(Z)
    p=d[base+['h','pos','mode','draw','x','wx','y','wy','zz','first']].copy()
    p['dx']=dx;p['dy']=dy;p['X']=X;p['Y']=Y;p['Z']=Z
    p['class']=np.select([(u.J>0)&(v.J>0),(u.J<0)&(v.J<0),(u.J==0)&(v.J==0)],['bothGood','bothBad','bothFlat'],default='other')
    p['positive']=w.J>0;p['zero']=w.J==0;p['negative']=w.J<0;p['joint']=w.joint>0
    p['interaction']=w.J-u.J-v.J
    p['bothJoint']=(u.joint>0)&(v.joint>0)
    p['safe']=p.joint&(u.loss>0)&(v.loss>0)
    p['signed']=(d.tx==dx)&(d.ty2==dy)
    pairs.append(p)
p=pd.concat(pairs,ignore_index=True)
def report(p,by,name,show=False):
    z=p.groupby(by).agg(total=('positive','size'),positive=('positive','sum'),zero=('zero','sum'),negative=('negative','sum'),joint=('joint','sum'),safe=('safe','sum'),meanInteraction=('interaction','mean'),seeds=('seed','nunique'))
    save(z,name,show)
report(p,['mode','class'],'pairs',True)
report(p,['class'],'pairedTotal',True)
report(p[p.bothJoint],['mode'],'bothJoint',True)
report(p[p.signed],['mode','class'],'signedPairs')
example=p[(p['class'].isin(['bothBad','bothFlat'])&p.positive)|((p['class']=='bothGood')&p.negative)]
save(example.sort_values(['safe','joint'],ascending=False).groupby('class').head(5),'examples')
print('bothBad to positive seeds',example[example['class']=='bothBad'].seed.nunique())
