import csv
from pathlib import Path
from io import StringIO
import pandas as pd
import numpy as np
files=sorted(Path('raw').glob('*.csv'))
assert len(files)==256 and not any(f.stat().st_size for f in Path('raw').glob('*.err'))
data={v:StringIO() for v in 'FSDE'}
for p in files:
    for line in open(p): data[line[0]].write(line[2:])
base=['seed','type','rev']
key=base+['k','arm']
def read(kind,cols):
    data[kind].seek(0)
    return pd.read_csv(data[kind],names=key+cols.split())
f=read('F','A B a b first repeat net live wa')
s=read('S','step A B a b first repeat net live ax bx shared avail row y0 y1 y2 y3')
d=read('D','pos policy draw q xA xB aa bb cells out')
e=read('E','step row q a b')
assert len(f)==2048 and set(f.seed)==set(range(29000,29256))
assert set(f.type)=={0,5} and set(f.rev)==set(f.arm)=={0,1}
assert not f.duplicated(base+['arm']).any()
assert (f.groupby(base)[['k','A','B','wa']].nunique()==1).all().all()
assert not e.duplicated(key).any() and not s.duplicated(key).any()
assert len(e)==f.k.sum() and (e.groupby(base+['k'])[['step','row']].nunique()==1).all().all()
assert not d.duplicated(key+['pos','policy','draw']).any()
assert (d.groupby(key+['pos','policy']).size()==8).all()
assert (d[d.policy=='U'].groupby(base+['pos','draw']).q.nunique()==1).all()
assert (d[d.k==0].groupby(base+['pos','policy','draw'])[['q','aa','bb','cells','out']].nunique()==1).all().all()
bc=lambda v:v.map(int.bit_count)
def flags(z):
    z['eligible']=bc(z.A)>=3
    z['kept']=z.eligible&(z['first']==0)
    z['gain']=bc(z.b)>bc(z.B)
    z['strong']=z.kept&z.gain&(z.live>0)
    z['J']=(bc(z.a)+bc(z.b))*12.5
    z['zero']=z.k==0
    z['same']=z.a==z.A
    z['Acorrect']=bc(z.a)
    z['Bcorrect']=bc(z.b)
    z['reused']=100*z['repeat']/z.k.replace(0,np.nan)
flags(f);flags(s)
assert s.eligible.all()
for k in (0,1,2,4,8,16,32):assert sum(s.k==k)==sum(f.eligible&(f.k>=k))
s['margin']=s[['y0','y1','y2','y3']].sub(1).abs().min(axis=1)
s['overlap']=s.shared/(s.ax+s.bx-s.shared).replace(0,np.nan)
s['errors']=15-s.b
for col in ['avail','errors']:
    u=s.pivot(index=base+['k'],columns='arm',values=col)
    s=s.merge((u[0]&u[1]).rename('common'+col).reset_index(),on=base+['k'])
s['stopped']=s.commonavail==0
s['noCommon']=s.commonerrors==0
s['noCandidate']=s.stopped&~s.noCommon
assert not (s.noCommon&~s.stopped).any()
s=s.merge(f[base+['arm','k']].rename(columns={'k':'last'}),on=base+['arm'])
assert not (s.stopped&(s.k<s['last'])).any()
v=d.merge(s[key+['a','b','row','kept']],on=key,validate='many_to_one')
assert len(v)==len(d)==16*len(s)+32*(s.row>=0).sum()
assert not ((v.xA==0)&(v.cells>0)).any() and not ((v.out==0)&(v.aa!=v.a)).any()
v['risk']=100.*(v.a!=v.aa)
v['raster']=100.*(v.out>0)
v['better']=100.*(bc(v.bb)>bc(v.b))
v['joint']=100.*((v.a==v.aa)&(bc(v.bb)>bc(v.b)))
v['originalJoint']=v.joint*v.kept
metrics=['risk','better','joint','cells','raster','originalJoint']
u=v.groupby(key+['policy'])[metrics].mean().unstack('policy')
s=s.join(u['risk']['U'].rename('risk'),on=key)
s=s.join(u['joint']['U'].rename('joint'),on=key)
s=s.join(u['joint']['P'].rename('probeJoint'),on=key)
def report(df,filename,show=True):
    df.to_csv(filename+'.csv',mode='x')
    if show:print(df.round(3).to_string())
g=f.groupby('arm')
report(g[['eligible','kept','gain','strong','same','zero']].sum().join(g[['k','J','reused']].mean()),'final')
tests=[]
def test(name,z):
    z=z.dropna()
    a=z.groupby(level='seed').mean()
    mu=a.mean();w=2.8*a.sem()
    tests.append([name,len(z),len(a),(a.abs()>1e-10).sum(),mu,mu-w,mu+w])
for name in ('kept','strong'):
    a=f.pivot(index=base,columns='arm',values=name).astype(float)
    test(name,100*(a[1]-a[0]))
p=s.pivot(index=base,columns=['arm','k'],values='risk')
change=[p[h,8]-p[h,0] for h in (0,1)]
test('M0 risk 8-0',change[0]);test('M1 risk 8-0',change[1]);test('risk difference',change[1]-change[0])
q=u['joint'].xs(8,level='k')
j=(q.P-q.C).unstack('arm').dropna()
test('P-C joint 8',j.mean(axis=1))
report(pd.DataFrame(tests,columns='comparison pairs seeds nonzero delta low high'.split()).set_index('comparison'),'primary')
fields=['kept','gain','strong','stopped','noCommon','noCandidate','reused','overlap','margin','risk','joint','probeJoint','Acorrect','Bcorrect']
def traj(t,name,show):
    z=t.groupby(['k','arm'])
    report(z.size().rename('states').to_frame().join(z[fields].mean()),name,show)
traj(s,'trajectory',True)
traj(s[s['last']>=8],'reached8',False)
traj(s[s.kept],'retained',False)
traj(s[s.stopped],'stopped',False)
traj(s[~s.stopped],'continuing',False)
report(v.groupby(['k','arm','policy','pos'])[metrics].mean(),'positions',False)
report(v.groupby(['k','arm','policy'])[metrics].mean(),'policies',False)
report(s.groupby(['k','arm'])[['ax','bx','shared','net','repeat','step','live']].mean(),'activity',False)
print('8-edit paired risks and joint rates, seed balanced')
for h in [0,1]:
    print(h,p[[ (h,0),(h,8) ]].dropna().groupby(level='seed').mean().mean().to_list())
print(q.loc[q.index.droplevel('arm').isin(j.index)].groupby(level='seed').mean().mean())
print(len(e),'edits',len(s),'checkpoints',len(v),'draws')
