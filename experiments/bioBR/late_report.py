import pandas as pd,numpy as np
def get(name):
 d=pd.concat([pd.read_csv(f'{name}{i}.csv') for i in range(8)])
 return d.query('top==1 and seed>=6000 and target>0 and target<15 and mode>=2')
x,y=get('run'),get('late')
assert len(x)==len(y)==1680
for z in (x,y):print(z[['exact','vote','blankvote','blankraw','edits']].mean(),z.blankvote.sum())
a=(y.groupby('seed').blankvote.mean()-x.groupby('seed').blankvote.mean()).values
print(a.mean(),np.quantile(np.random.default_rng(725).choice(a,(5000,120)).mean(1),[.025,.975]))
print(y.groupby('target').blankvote.mean())
print(pd.crosstab(y.exact,y.blankvote))
