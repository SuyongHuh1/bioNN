from pathlib import Path
import csv
import pandas as pd
import numpy as np
S=[];D=[]
files=sorted(Path('raw').glob('*.csv'))
assert len(files)==320 and not any(f.stat().st_size for f in Path('raw').glob('*.err'))
for f in files:
    for kind,*row in csv.reader(open(f)):
        assert kind in ('S','D')
        (S if kind=='S' else D).append(list(map(int,row)))
k=['seed','N','type','rev','r']
s=pd.DataFrame(S,columns=k+'A B wa far near'.split())
d=pd.DataFrame(D,columns=k+'arm draw q live AA BB cells bCells out bout'.split())
assert not s.duplicated(k).any() and not d.duplicated(k+['arm','draw']).any()
for n,size in [(512,256),(1024,64)]:
    z=s[s.N==n]
    assert len(z)==16*size and set(z.seed)==set(range(28000,28000+size))
    assert set(z.rev)=={0,1} and set(z.type)=={0,5} and set(z.r)==set(range(4))
assert (s.groupby(k[:-1])[['A','B','wa']].nunique()==1).all().all()
s['a']=s.A.map(int.bit_count)
s['error']=(s.B & (2**s.r))==0
s['pair']=s.error & (s.far>0) & (s.near>0)
s['missing']=s.error & ~s.pair
s['eligible']=s.a>=3
assert set(d.arm)=={0,1} and set(d.draw)==set(range(32))
assert (d.groupby(k+['arm']).size()==32).all()
assert (d.groupby(k).size()==64).all()
x=d.merge(s,on=k,validate='many_to_one')
assert len(d)==len(x)==64*s.pair.sum() and x.pair.all()
assert (x.q<8*x.N).all() and (x.cells<=x.N).all()
assert not ((x.live==0)&(x.cells>0)).any()
assert ((x.A ^ x.AA)&~x.live).eq(0).all()
assert not ((x.out==0)&(x.A!=x.AA)).any()
assert not ((x.bout==0)&(x.B!=x.BB)).any()
x['inactive']=x.live==0
x['keep']=x.AA==x.A
x['loss']=x.AA.map(int.bit_count)<x.a
x['lostAny']=(x.A&~x.AA)!=0
x['raster']=x.out>0
x['spread']=x.cells>0
x['corrected']=(x.BB & (2**x.r))!=0
x['gain']=x.BB.map(int.bit_count)>x.B.map(int.bit_count)
x['joint']=x.keep & x.gain
x['activeJoint']=x.joint & ~x.inactive
x['worse']=x.BB.map(int.bit_count)<x.B.map(int.bit_count)
cols='inactive keep loss lostAny raster spread cells corrected gain joint activeJoint worse bCells'.split()
res=[];counts=[]
for n in (512,1024):
 for name,sel in [('eligible',s.eligible),('all',s.a>=0),('perfect',s.a==4),('T0',s.eligible&(s.type==0)),('T5',s.eligible&(s.type==5))]:
    st=s[sel & (s.N==n)]
    counts.append([n,name,len(st)//4,st.error.sum(),st.missing.sum(),st.pair.sum(),st[st.B==15].shape[0]//4])
    u=x.merge(st[k],on=k)
    for active in (False,True):
        z=u[~u.inactive] if active else u
        y=z.groupby(k+['arm'])[cols].mean().unstack('arm').dropna()
        v=y.groupby(level=k[:-1]).mean()
        m=v.groupby(level='seed').mean()
        for metric in cols:
            a=m[metric]*(1 if metric in ('cells','bCells') else 100)
            diff=a[1]-a[0]
            mu=diff.mean();w=2.8*diff.sem()
            res.append([n,name,active,metric,len(y),len(v),len(m),(diff.abs()>1e-12).sum(),a[0].mean(),a[1].mean(),mu,mu-w,mu+w])
t=pd.DataFrame(res,columns='N subset activeOnly metric rows states seeds nonzero far near delta low high'.split())
t.to_csv('metrics.csv',index=False,mode='x')
c=pd.DataFrame(counts,columns='N subset states errors missing pairs Bperfect'.split())
c.to_csv('coverage.csv',index=False,mode='x')
print(c.to_string(index=False))
p=t[(t.N==512)&(t.subset=='eligible')&((~t.activeOnly&t.metric.isin(['inactive','keep','cells','joint']))|(t.activeOnly&(t.metric=='keep')))]
p.to_csv('primary.csv',index=False,mode='x')
print(p.round(5).to_string(index=False))
print(t[(t.N==512)&(t.subset=='eligible')&~t.activeOnly].round(4).to_string(index=False))
print(len(x),'draws',len(x.drop_duplicates(k[:-1]+['q'])),'distinct interventions within states')
