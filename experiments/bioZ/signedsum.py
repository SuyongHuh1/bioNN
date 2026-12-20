import pandas as pd
u=pd.read_csv('signed.csv')
def report(keys,file):
 g=u.groupby(keys)
 a=g.sum()
 b=g.mean()
 t=pd.DataFrame({'n':g.size(),'needed':b.needed,'fix':a.corrected/a.needed,'keep':1-a.damaged/a.unchanged,'exact':b.exact,'cuts':b.cuts,'probes':b.probes,'perfect':g.apply(lambda x:((x.corrected==x.needed)&(x.damaged==0)).mean(),include_groups=False)})
 t.to_csv("signed"+file+'.csv')
 return t
a=report(['outputs','broken','method'],'methods')
print(a.loc[4,2].round(4).to_string())
print(a.xs("best128",level="method").round(4).to_string())
b=report(['outputs','broken','method','depth'],'depth')
print(b.loc[4,2,'best128'].round(4).to_string())
c=pd.read_csv("signed_collapse.csv",header=None)
print(c.groupby(0)[2].agg(['mean','max',lambda v:(v==0).mean()]))
