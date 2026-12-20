import pandas as pd,numpy as np
a=pd.read_csv('a.csv')
assert len(a)==86400 and (a.harm<=a.local).all()
a['harmful']=a.harm>0
print('damage',a[a.m==0].groupby('on').harmful.agg(['size','sum']))
z=a[a.harmful]
for keys in [['m'],['on','m'],['d','m']]:
 t=z.groupby(keys)[['p1','p8','p32','cover8','unique8']].mean()
 print(t.round(5));t.to_csv('A'+'_'.join(keys)+'.csv')
w=a.pivot(index=['d','seed','layer','k'],columns='m',values='p8')
rng=np.random.default_rng(730); ix=rng.integers(0,80,(4000,5,80))+np.arange(5)[None,:,None]*80
for m in [1,2]:
 v=(w[m]-w[0]).groupby(['d','seed']).sum().values
 den=(w[0]>0).groupby(['d','seed']).sum().values
 print(m,np.quantile(v[ix].sum((1,2))/den[ix].sum((1,2)),[.025,.975]),'worse',((w[m]<w[0])&(w[0]>0)).sum())
b=pd.read_csv('b.csv')
assert len(b)==2016*8 and (b[b['mode']==3].intact==1).all()
assert np.allclose(b.external+b.replays,b.n)
r=b.groupby(['n','mode']).mean().drop(columns=['id','dist']);r['reject']=r.veto/r.unsafe
print(r.round(5).to_string());r.to_csv('B.csv')
