import pandas as pd
a=pd.concat(pd.read_csv('verify%d.csv'%i) for i in range(4))
b=pd.read_csv('ref.csv')
keys=['seed','type','home','end','rev','mode']
c=a.merge(b,on=keys,validate='1:1',suffixes=['','_orig'])
assert len(c)==len(a)==len(b)
for col in ['init','final','errors','edits','zero','multi','changed','noise']:
 print(col,(c[col]!=c[col+'_orig']).sum())
 assert c[col].equals(c[col+'_orig'])
