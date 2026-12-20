import numpy as np,pandas as pd,sys
name=sys.argv[1]
a=pd.concat([pd.read_csv(f'{name}{d}.csv') for d in (4,8,12,20)])
assert a.groupby(['depth','seed']).size().nunique()==1
def calc(x):
 return pd.Series(dict(n=len(x),fix=x.fix.sum()/x.need.sum(),keep=1-x.damage.sum()/(128-x.need).sum(),perfect=((x.need==x.fix)&(x.damage==0)).mean(),exact=x.exact.mean(),top=x.top.mean(),harm=x.harm.mean(),exposure=x.exposure.mean(),active=x.occupancy.mean(),flips=x.flips.sum()/(x.events.sum()*8),probes=x.queries.mean()))
for level in [[],['depth']]:
 t=a.groupby(level+['blocks','mode']).apply(calc,include_groups=False)
 t.to_csv(name+('depth' if level else 'summary')+'.csv')
 if not level:print(t.round(4).to_string())
