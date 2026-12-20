import pandas as pd
from pathlib import Path
from io import StringIO

files=sorted(Path('raw').glob('*.csv'))
assert len(files)==320 and not any(f.stat().st_size for f in Path('raw').glob('*.err'))
names='seed N type rev arm A pre AB B edA edits errors net active distinct receivers through routes fired sent candidates targets path events'.split()
x=pd.read_csv(StringIO(''.join(f.read_text() for f in files)),names=names,dtype={'path':str,'events':str})
key=['N','seed','type','rev']
assert not x.duplicated(key+['arm']).any()
for n,num in [(512,256),(1024,64)]:
    z=x[x.N==n]
    assert len(z)==num*28 and set(z.seed)==set(range(27000,27000+num))
    assert set(z.type)=={0,5} and set(z.rev)=={0,1}
    assert set(z.arm)=={'Z','L0','L1','L2','L3','M0','M1'}
const='A pre edA through routes fired sent candidates targets'.split()
assert (x.groupby(key)[const].nunique()==1).all().all()
assert (x.groupby(key[:3])[['through','routes']].nunique()==1).all().all()
assert (x.fired<=x.through).all() and (x.sent<=x.routes).all()
assert (x.active<=x.net).all() and (x.net<=x.distinct).all() and (x.distinct<=x.edits).all()
for r in x.itertuples():
    assert len(r.events)==len(r.path)==128 and int(r.path[-1],16)==r.AB
    prev=r.A
    for m,e in zip(r.path,r.events):
        if e=='0':assert int(m,16)==prev
        prev=int(m,16)
    if r.arm[0]=='M':assert r.edits==r.events.count('1')
    if not r.edits:assert r.B==r.pre and r.A==r.AB
    if r.arm=='Z':assert r.edits==0
m=x[x.arm.str.startswith('M')]
assert (m.groupby(key).events.nunique()==1).all()
count=lambda z:z.map(int.bit_count)
x['eligible']=count(x.A)>=3
x['kept']=x.eligible & (x.path==x.A.map(lambda a:format(a,'x')*128))
x['sameEnd']=x.eligible & (x.A==x.AB)
x['Bplus']=count(x.B)>count(x.pre)
x['both']=x.kept & x.Bplus
x['strong']=x.both & (x.active>0)
x['J']=(count(x.AB)+count(x.B))*12.5
x['zero']=x.edits==0
x['keptZero']=x.kept & x.zero
def summarize(z):
    g=z.groupby(['N','arm'])
    y=g[['eligible','kept','sameEnd','Bplus','both','strong','zero','keptZero']].sum()
    y['total']=g.size()
    y['givenA']=100*y.kept/y.eligible
    y['successGivenA']=100*y.strong/y.eligible
    return y.join(g[['J','edits','distinct','receivers']].mean())
def save(y,name):
    y.to_csv(name+'.csv',mode='x')
    print(y.round(4).to_string())
save(summarize(x),'summary')
save(summarize(x[x.arm.str.startswith('M') & ~x.zero]),'positive')
d=[]
for arm in ['L','M']:
    for metric in ['kept','strong','J']:
        v=x[x.N==512].groupby(['seed','arm'])[metric].mean().unstack()
        diff=(v[arm+'1']-v[arm+'0'])*(1 if metric=='J' else 100)
        mu=diff.mean();w=2.8*diff.sem()
        d.append([arm,metric,(diff!=0).sum(),mu,mu-w,mu+w,diff.std()])
save(pd.DataFrame(d,columns='pair metric nonzero mean low high sd'.split()).set_index(['pair','metric']),'contrasts')
z=x[(x.seed<27064)&(x.arm=='L0')]
measures=const[3:]+['distinct','receivers','J']
save(z.groupby(['N','type'])[measures].mean(),'types')
save(z.groupby('N')[measures].mean(),'scale')
save(x[x.seed<27064].groupby(['N','arm'])[['J','distinct','receivers','edits']].mean(),'armScale')
x[x.strong].to_csv('cases.csv',mode='x',index=False)
