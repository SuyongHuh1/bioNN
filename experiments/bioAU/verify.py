import pandas as pd,numpy as np,glob
def get(p):
 a=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(p+'[0-9]*.csv'))])
 return a[a.epoch==64].set_index(['d','seed','lesion','mode']).sort_index()
def sel(a,m):return a.xs(m,level='mode')
raw=get('raw')
assert sel(raw,'clean').edits.sum()==0 and sel(raw,'clean').newfix.sum()==0
assert (sel(raw,'own').edits==sel(raw,'random').edits).all()
a=get('same');b=get('replay');c=get('split')
rng=np.random.default_rng(858)
rows=[]
for label,x,y in [('gate_vs_own',sel(a,'gate'),sel(a,'own')),('jointgate_vs_gate',sel(a,'jointgate'),sel(a,'gate')),('repeat_vs_split',sel(b,'jointgate'),sel(c,'jointgate'))]:
 assert len(x)==800 and (x.need==y.need).all()
 v=pd.DataFrame(dict(f=x.fix-y.fix,k=y.damage-x.damage,n=x.need,r=128-x.need)).groupby(level=['d','seed']).sum()
 ids=rng.integers(len(v),size=(5000,len(v)))
 for i,j in [('f','n'),('k','r')]:
  est=v[i].to_numpy()[ids].sum(1)/v[j].to_numpy()[ids].sum(1)
  rows.append([label,i,v[i].sum()/v[j].sum(),*np.quantile(est,[.025,.975])])
t=pd.DataFrame(rows,columns=['comparison','metric','diff','lo','hi'])
print(t);t.to_csv('ci.csv',index=False)
