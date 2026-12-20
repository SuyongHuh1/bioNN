import numpy as np, pandas as pd, glob,sys
p=sys.argv[1]
a=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(p+'[0-9]*.csv'))],ignore_index=True)
assert a.groupby(['d','seed','lesion','mode']).size().eq(4).all()
if p=='raw':assert (a[a['mode']=='own'].edits.values==a[a['mode']=='random'].edits.values).all()
b=a[(a.epoch==0)&(a['mode']=='own')].copy();b['mode']='frozen'
a=pd.concat([b,a[a.epoch>0]],ignore_index=True)
def metrics(x):
 return pd.Series(dict(n=len(x),visible=(x.need>0).sum(),need=x.need.mean(),rate=x.rate.mean(),trainrate=x.trainrate.mean(),bitdiff=x.bitdiff.mean(),fix=x.fix.sum()/x.need.sum(),keep=1-x.damage.sum()/(128-x.need).sum(),acc=x.accuracy.mean(),edits=x.edits.mean(),bystanders=x.bystanders.mean(),restored=x.restored.mean()/4,exchange=x.exchange.mean(),drift=x.drift.mean(),constant=x.dead.mean(),newfix=x.newfix.sum()/x.need.sum(),newkeep=1-x.newdamage.sum()/(128-x.need).sum()))
z=a[a.epoch.isin([0,64])]
for col,name in [(['mode'],'overall'),(['d','mode'],'depth'),(['lesion','mode'],'type'),(['d','lesion','mode'],'full'),(['mode','epoch'],'time')]:
 t=(z if name!='time' else a).groupby(col).apply(metrics,include_groups=False)
 t.to_csv(p+name+'.csv')
 if name=='overall':print(t.round(4).to_string())
 if name=='depth':print(t.loc[(slice(None),['frozen','own']),['rate','fix','keep','acc','bystanders','exchange']].round(4))
 if name=='type':print(t.loc[(slice(None),['frozen','own']),['rate','fix','keep','acc','bystanders','exchange']].round(4))
