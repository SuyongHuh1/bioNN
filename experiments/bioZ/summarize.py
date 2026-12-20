import pandas as pd
z=pd.read_csv('z1.csv')
for name,b in [('all',z),('first',z[z.layer==1])]:
 a=b.groupby('depth').sum()
 a['precision']=a.raw_tp/a.raw
 a['recall']=a.gate_tp/a.truth
 print(name,a[['truth','precision','recall']])
 a.to_csv(name+'.csv')
u=pd.read_csv('repair.csv')
def report(keys,file):
 g=u.groupby(keys)
 a=g.sum()
 b=g.mean()
 t=pd.DataFrame({'n':g.size(),'needed':b.needed,'fix':a.corrected/a.needed,'keep':1-a.damaged/a.unchanged,'exact':b.exact,'cuts':b.cuts,'probes':b.probes,'perfect':g.apply(lambda x:((x.corrected==x.needed)&(x.damaged==0)).mean(),include_groups=False)})
 t.to_csv(file+'.csv')
 return t
a=report(['outputs','broken','method'],'methods')
print(a.loc[1,1].round(4).to_string())
print(a.xs('paired',level='method').round(4).to_string())
b=report(['outputs','broken','method','depth'],'depth')
print(b.loc[4,2,'paired'].round(4).to_string())
print(b.loc[1,1,'gate_net'].round(4).to_string())
