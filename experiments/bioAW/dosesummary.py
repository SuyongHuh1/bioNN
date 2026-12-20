import pandas as pd
import glob
a=pd.concat([pd.read_csv(f).assign(n=int(f.split('_')[-1][:-4])) for f in glob.glob('dose_*.csv')])
assert len(a)==4800
a=a[a.epoch>0]
assert (a.groupby(['seed','d','lesion']).need.nunique()==1).all()
for keys in [['n','mode'],['n','mode','d']]:
 b=a.groupby(keys)
 t=b[['accuracy','edits','bystanders','restored']].mean()
 t['fix']=b.fix.sum()/b.need.sum()
 t['keep']=1-b.damage.sum()/(128*b.size()-b.need.sum())
 t.to_csv('dosemetrics%d.csv'%len(keys))
 if len(keys)==2:print(t.round(4).to_string())
 else:print(t.loc[64,'paired'].round(4))
