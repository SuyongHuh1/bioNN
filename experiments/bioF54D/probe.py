from analysis import *
x=read('probe')
assert x.seed.nunique()==128 and not x.duplicated(['seed','type','row','q']).any()
print('N',len(x),'hits',x.hit.sum())
x['bin']=np.floor(np.log2(x['now'])).astype(int)
for var,extra in [('now',[]),('past',[]),('past',['bin']),('past',['now'])]:
 g=x.groupby(['seed','type','row','group']+extra,sort=False)
 h=g.hit.transform('sum');n=g.hit.transform('size')
 rank=g[var].rank()
 a=pd.DataFrame(dict(u=x.hit*(rank-(h+1)/2),pairs=x.hit*(n-h)))
 t=a.groupby(x.seed).sum()
 r=100*t.u/t.pairs.replace(0,np.nan)
 print(var,extra,'seeds',r.count(),'pairs',t.pairs.sum(),'AUC',ci(r),'pooled',100*t.u.sum()/t.pairs.sum())
