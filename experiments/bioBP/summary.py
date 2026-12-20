import pandas as pd,numpy as np
m=['short','mid','long','global','local','shuffle','instant','ginstant']
s=pd.concat([pd.read_csv(f's{i}.csv') for i in range(8)])
assert len(s)==8*2016*12
s['mode']=s['mode'].map(dict(enumerate(m)))
assert np.allclose(s[s.rest==0].bits,s[s.rest==0].adds-s[s.rest==0].loss)
a=s.groupby(['noise','step','rest','mode']).mean().drop(columns=['id','k'])
a.to_csv('small.csv')
print(a.loc[0,512,64].round(4).to_string())
print(a.loc[0,512].perfect.unstack().T.round(4))
print(a.loc[1,512].perfect.unstack().T.round(4))
print(a.loc[0,128,64].round(4).to_string())
s.groupby(['noise','step','rest','k','mode']).perfect.mean().unstack().to_csv('distance.csv')
d=pd.concat([pd.read_csv(f'd{i}.csv') for i in [8,12,20]])
assert (d.groupby(['d','seed','t']).size()==24).all()
d['mode']=d['mode'].map(dict(enumerate(m)))
d['base']=1-d.need/128
d['acc']=d.base+(d.fix-d.hurt)/128
g=d.groupby(['rest','mode'])
b=g[['base','acc','active','edits','exact']].mean()
b['corrected']=g.fix.sum()/g.need.sum()
b['retained']=1-g.hurt.sum()/(128*g.size()-g.need.sum())
b.to_csv('deep.csv')
print(len(d)//24,b.loc[64].round(5).to_string())
print(b.acc.unstack().T.round(4))
f=pd.read_csv('free.csv')
assert len(f)==2016*36
q=f.groupby(['noise','step','rest','mode']).mean().drop(columns='id')
q.to_csv('free_summary.csv')
print(q.loc[0,512].round(5))
print(q.loc[1,512].round(5))
print(q.loc[0,128,64].round(4))
x=d[d.rest==64].pivot(index=['d','seed','t'],columns='mode',values='acc')
x['base']=d[d.rest==64].groupby(['d','seed','t']).base.mean()
rng=np.random.default_rng(124)
idx=pd.MultiIndex.from_product([[8,12,20],range(4600,4680)])
ix=rng.integers(0,80,(4000,3,80))+np.arange(3)[None,:,None]*80
for m,n in [('local','base'),('local','shuffle'),('ginstant','base')]:
 v=x[m]-x[n];r=v.groupby(['d','seed']).agg(['sum','count']).reindex(idx,fill_value=0)
 print(m,n,v.mean(),np.quantile(r['sum'].values[ix].sum((1,2))/r['count'].values[ix].sum((1,2)),[.025,.975]),(v>0).sum(),(v<0).sum())
a=pd.concat([pd.read_csv(f'm{i}.csv') for i in [8,12,20]])
assert (a.groupby(['d','seed','t']).size()==4).all()
assert a.groupby(['d','seed','t']).need.first().equals(d.groupby(['d','seed','t']).need.first())
a['acc']=1-(a.need-a.fix+a.hurt)/128
g=a.groupby(['step','mode'])
b=g[['acc','edits','active','exact']].mean()
b['corrected']=g.fix.sum()/g.need.sum()
b['retained']=1-g.hurt.sum()/(128*g.size()-g.need.sum())
print(b.round(5));b.to_csv('minimal.csv')
