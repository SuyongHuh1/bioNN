from analysis import x
import pandas as pd
a=pd.concat(pd.read_csv(f'control{i}.csv') for i in range(8))
assert len(a)==512
a['acc']=a.final.map(lambda n:bin(n).count('1')*25)
a['perfect']=100*(a.final==15)
print(a.groupby('mode')[['acc','perfect','edits','errors']].mean())
for m in [1,2]:
 b=a[a['mode']==m].groupby('seed').acc.mean()
 v=x.query('mode==1 and home==1 and end==22').groupby('seed').acc.mean()-b
 print(m,v.mean(),v.sem()*1.96)
print(x.query('mode==1 and home==1 and end==22').groupby('type')[['edits','errors','zero','multi']].mean())
