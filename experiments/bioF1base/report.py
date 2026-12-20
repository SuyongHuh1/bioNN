import numpy as np,pandas as pd
keys=['graph','inh','het','delay']
def get(s):
 x=pd.concat([pd.read_csv(f'f{s}_{i}.csv') for i in range(8)],ignore_index=True)
 assert len(x)==(64 if s==0 else 128)*64*8 and not x.duplicated(['seed','t']+keys).any()
 assert (x['decode']<=x.states/16+1e-7).all()
 return x
def summarize(x):
 m=x[x.t==64].groupby(keys).mean(numeric_only=True).drop(columns=['seed','t'])
 m['score']=m[['decode','lagnoisy']].min(axis=1)
 return m.sort_values(['score','bits'],ascending=False)
a=get(0);d=summarize(a);d.to_csv('dev.csv')
w=d.index[0];print('chosen',w)
v=get(1000);h=summarize(v);h.to_csv('confirm.csv')
print(h.head(10).round(3).to_string())
print('dev',d.loc[w].round(3).to_dict())
print('chosen',h.loc[w].round(3).to_dict())
print(v.query('t==64').groupby(['graph','inh'])[['activity','bits','decode','far','lagnoisy','damage','flip','quiet','saturated']].mean().round(3))
v.groupby(keys+['t']).mean().to_csv('curves.csv')
top=v.set_index(keys).sort_index().loc[w]
print(top.groupby('t').mean().round(3).to_string())
print(top.query('t==64').describe().round(3).to_string())
