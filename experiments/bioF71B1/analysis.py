from pathlib import Path
import pandas as pd
import numpy as np
from io import StringIO

cols='seed N K type rev L phase pool A pre a b c d errors writes debt net active path'.split()
files=sorted(Path('raw').glob('*.csv'))
assert len(files)==384 and not any(f.stat().st_size for f in Path('raw').glob('*.err'))
x=pd.read_csv(StringIO(''.join(f.read_text() for f in files)),names=cols,dtype={'path':str})
ix=['N','K','seed','type','rev','L']
assert len(x)==17920 and not x.duplicated(ix+['phase']).any()
for (n,k),z in x.groupby(['N','K']):
    cnt=256 if (n,k)==(512,2) else 64
    assert len(z)==cnt*20*k and set(z.seed)==set(range(26000,26000+cnt))
    assert set(z.phase)==set(range(k)) and set(z.L)==set(range(5))
    assert set(z.type)=={0,5} and set(z.rev)=={0,1}
a=x[(x.seed<=26063)&(x.N==512)&(x.phase<2)].drop(columns='K')
assert a.duplicated().sum()==len(a)//2
budget=x.pivot(index=ix[:-1]+['phase'],columns='L',values='writes')
debt=x.pivot(index=ix[:-1]+['phase'],columns='L',values='debt')
assert (budget[0]==budget[4]+debt[4]).all()
bc=lambda a:a.map(int.bit_count)
x=x.sort_values(ix+['phase'])
x['same']=x.apply(lambda r: int(r.phase==0 or r.path==format(r.A,'x')*128),axis=1)
assert all(len(r.path)==128 and int(r.path[-1],16)==r.a for r in x.itertuples() if r.phase)
x['kept']=x.groupby(ix).same.cummin()
x['cost']=x.groupby(ix).writes.cumsum()
x['spent']=x.groupby(ix).debt.cumsum()
x['A0']=bc(x.A)
x['eligible']=(x.A0>=3).astype(int)
x['Bplus']=(bc(x.b)>bc(x.pre)).astype(int)
x['both']=x.eligible*x.kept*x.Bplus
x['strong']=x.both*(x.active>0)
x['recovered']=((x.A==x.a)&(x.kept==0)).astype(int)
x['finalA']=(x.A==x.a).astype(int)
x['matched']=(x.spent==0).astype(int)
for v in 'abcd':x[v]=bc(x[v])
x['J']=x[list('abcd')].sum(axis=1)*25/(x.phase+1)
x['Binitial']=bc(x.pre)
f=x[x.phase==x.K-1].copy()
f.loc[f.K==4,['both','strong','Bplus']]=np.nan
f.loc[f.K==2,['c','d']]=np.nan
f['eligibleKept']=f.eligible*f.kept
f['eligibleFinal']=f.eligible*f.finalA
by=['N','K','L']
g=f.groupby(by)
summary=g[['J','A0','Binitial','a','b','c','d','cost','pool','spent','matched']].mean()
summary['count']=g.size()
for v in ['eligible','eligibleKept','eligibleFinal','Bplus','both','strong']:
    summary[v]=g[v].sum(min_count=1)
summary['successGivenA']=summary.strong/summary.eligible
summary.to_csv('summary.csv',mode='x')
print(summary.round(4).to_string())
d=[]
for (n,k),z in f.groupby(['N','K']):
    for col in (['J','strong'] if k==2 else ['J','eligibleKept']):
        m=z.groupby(['seed','L'])[col].mean().unstack()
        for l in range(1,5):
            diff=(m[l]-m[0])*(1 if col=='J' else 100)
            avg=diff.mean();ci=2.8*diff.sem()
            d.append([n,k,col,l,len(m),(diff!=0).sum(),avg,avg-ci,avg+ci,diff.std()])
delta=pd.DataFrame(d,columns='N K metric L seeds nonzero mean low high sd'.split())
delta.to_csv('contrasts.csv',index=False,mode='x')
print(delta.round(4).to_string(index=False))
print('L4 write deficit by phase')
print(x[x.L==4].groupby(['N','K','phase']).debt.agg(['mean','max','sum']))
print('L0 total budget by phase')
print(x[x.L==0].groupby(['N','K','phase']).writes.sum())
f[(f.K==2)&(f.strong==1)].to_csv('cases.csv',index=False,mode='x')
