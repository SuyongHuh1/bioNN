import pandas as pd
key=['seed','type','rev','phase']
x=pd.read_csv('confirm/results.csv').pivot(index=key,columns='name',values='J').join(pd.read_csv('confirm/proof.csv').set_index(key).proof).fillna({'proof':'collision'})
f=x.xs('F',level='phase')
print((f.drop(columns='proof')==100).groupby(f.proof).sum())
print(f[(f.B4<100)&(f.B5==100)].to_string())
print(f.loc[(25003,5,1)])
print(f[(f.B3<100)&(f.B4==100)].proof.value_counts())
print((f.B4==f.B5).sum())
