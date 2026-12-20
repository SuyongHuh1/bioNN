import pandas as pd
a=pd.concat(pd.read_csv('up%d.csv'%i) for i in range(8))
assert len(a)==4064
x=a.pivot(index=['seed','type','a'],columns=['end','kind'])
eq=x.init[14,0]==x.init[22,0]
for t in [14,22]:
 pair=x.safe[t,2]+x.safe[t,3]>0
 one=x.safe[t,0]+x.safe[t,1]>0
 strict=pair&(x['fix'][t,0]+x['fix'][t,1]==0)
 print(t,'single',one.sum(),'pair',pair.sum(),'pair only',(pair&~one).sum(),'strict',strict.sum(),'same4',eq.sum(),'pair matched',pair[eq].sum())
