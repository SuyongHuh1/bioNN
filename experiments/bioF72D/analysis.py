from pathlib import Path
import pandas as pd
import csv,collections
files=sorted(Path('raw').glob('*.csv'))
assert len(files)==256 and not any(f.stat().st_size for f in Path('raw').glob('*.err'))
S=[];N=[];E=[];D=[];out=[]
bc=int.bit_count
def add(g,case,y,z):
    q,src,w,bin,hit,t,port,single=y
    assert x[0]!=q and abs(w) in (1,2) and port>0
    assert not ((z^before)&~255)
    def joint(m):return m%16==before%16 and bc(m)>bc(before)
    def loss(m):return bc(m%16)<bc(before%16)
    u=x[-1]
    dx,dy,dz=[bc(m)-bc(before) for m in (u,single,z)]
    both=joint(z)
    out.append([*key,g,case,x[0],q,before,u,single,z,first,100*both,100*(both and not joint(u) and not joint(single)),12.5*dz,100*loss(z),100*(both and first==0),12.5*(dz-dx-dy),int(u==single==before),int(u==single==before and both),int(u%16!=before%16 and single%16!=before%16 and both),int(loss(u) and loss(single) and both),int(joint(u) and joint(single)),int(joint(u) and joint(single) and both),int(dx<0 and dy<0 and dz>0),int(dx==dy==0 and dz>0),int(dz>0),int(dz<0),100*joint(single),100*joint(u)])
for f in files:
    key=None
    for r in csv.reader(open(f)):
        kind=r[0];a=list(map(int,r[1:]))
        if kind=='S':S.append(a);key=None
        elif kind=='E':E.append(a)
        elif kind=='N':N.append(a)
        elif kind=='D':
            key=a[:6];first,before=a[6:8];x=a[8:16]
            assert len(a)==25
            D.append(key)
            add('U',0,a[16:24],a[-1])
        else:
            assert kind=='P' and len(a)==21 and key is not None
            g,n,ctrl=a[:3];y=a[3:11];c=a[12:20]
            assert y[2:5]==c[2:5] and y[0]!=c[0] and n*ctrl>0
            def relation(v):
                i,j=x[0]//8,v[0]//8
                if g>=3:assert len(set([x[1],v[1],i,j]))==4
                if g==3:assert x[5]>=0 and v[5]>=0
                if g==4:assert min(abs(i-j),512-abs(i-j))>32
                return [i==j,x[1]==v[1],x[1]==j or v[1]==i,abs(x[5]-v[5])<=1,bool(x[6]&v[6])][g]
            assert relation(y) and not relation(c)
            add('RSLTO'[g],1,y,a[11]);add('RSLTO'[g],0,c,a[20])
keys=['seed','type','rev','path','pos','draw']
d=pd.DataFrame(out,columns=keys+'group case x y before one two both first joint exclusive J loss original interaction flat flatJoint bothChangeJoint bothLossJoint singleGood keepGood badReverse zeroGain gain harm yJoint xJoint'.split())
s=pd.DataFrame(S,columns='seed type rev A B wa ed step r0 r1'.split())
assert len(s)==1024 and not s.duplicated(keys[:3]).any() and set(s.seed)==set(range(32000,32256))
assert len(E)==2*s.ed.sum() and len(N)==sum((s.r0>=0)&(s.r1>=0))
inc=sum(min(v[3:])>=2 for v in N)
assert inc*64==len(D) and not d.duplicated(keys+['group','case']).any()
assert (d[d.group=='U'].groupby(keys[:5]).size()==16).all()
assert (d[d.group!='U'].groupby(keys+['group']).size()==2).all()
print('initial eligible reached both included seeds draws',len(s),sum(s.A.map(bc)>=3),sum(s.ed==8),len(N),inc,d.seed.nunique(),len(D))
def save(z,name,show=False):
    z.to_csv(name+'.csv',mode='x')
    if show:print(z.round(5).to_string())
m=['joint','exclusive','J','loss','original','interaction','yJoint','xJoint']
g=['group','case']
cond=d.groupby(g+keys[:5])[m].mean().groupby(level=g+keys[:3]).mean()
v=cond.groupby(level=g+['seed']).mean()
avg=v.groupby(level=g).mean()
save(avg,'summary',True)
save(pd.concat([d.groupby(g).size().rename('draws'),(100*d.groupby(g).size()/len(D)).rename('pct'),cond.groupby(level=g).size().rename('conditions'),v.groupby(level=g).size().rename('seeds')],axis=1),'coverage',True)
test=[]
for label in 'RSLTO':
    t=v.loc[label]
    diff=t.loc[1]-t.loc[0]
    assert diff.notna().all().all() and abs(diff.xJoint).max()<1e-10
    for c in m[:4]:
        y=diff[c];mu=y.mean();w=3.1*y.sem()
        test.append([label,c,len(y),(y.abs()>1e-10).sum(),mu,mu-w,mu+w])
save(pd.DataFrame(test,columns='group metric seeds nonzero mean low high'.split()).set_index(['group','metric']),'tests',True)
def counts(t,name):
    cols=['flat','flatJoint','bothChangeJoint','bothLossJoint','singleGood','keepGood','badReverse','zeroGain','gain','harm']
    save(t.groupby(g).size().rename('n').to_frame().join(t.groupby(g)[cols].sum()),name)
counts(d,'events')
d['lo']=d[['x','y']].min(axis=1);d['hi']=d[['x','y']].max(axis=1)
unique=keys[:4]+['lo','hi']
assert (d.groupby(unique).both.nunique()==1).all()
counts(d.drop_duplicates(g+unique),'unique')
du=d.drop_duplicates(unique)
print('distinct pairs',len(du),'both loss then joint',du.bothLossJoint.sum(),'flat then joint',du.flatJoint.sum())
save(du[(du.bothLossJoint==1)|(du.badReverse==1)].set_index(keys),'special')
save(du[du.flatJoint==1].groupby('group').head(4).set_index(keys),'examples')
for c in ['type','pos']:
    save(d.groupby(g+keys[:5])[m].mean().groupby(level=g+[c,'seed']).mean().groupby(level=g+[c]).mean(),c)
