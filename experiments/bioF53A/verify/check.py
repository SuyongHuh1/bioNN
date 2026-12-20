import pandas as pd
a=pd.concat(pd.read_csv('run%d.csv'%i) for i in range(8))
b=pd.read_csv('reference.csv')
x=a.merge(b,on=['seed','type','rev'],suffixes=['_new','_old'])
assert len(x)==256
for i,j in [('init_new','init_old'),('final','end_old'),('proposals','edits'),('random','fb')]:
 print(i,(x[i]!=x[j]).sum())
 assert (x[i]==x[j]).all()
