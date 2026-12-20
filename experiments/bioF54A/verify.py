import pandas as pd
def load(k):return pd.concat(pd.read_csv(k+str(i)+'.csv') for i in range(8))
a=load('verify')
b=pd.read_csv('reference.csv')
j=a.merge(b,on=['seed','type','end','rev'],suffixes=['','_old'])
assert len(j)==256*2
for k,l in [('init','init_old'),('final','final_old'),('edits','proposals'),('changed','changed_old')]:
 print(k,(j[k]!=j[l]).sum())
 assert j[k].equals(j[l])
