import pandas as pd
a=pd.read_csv('matched.csv')
assert len(a)==4608 and (a.pairs>=a.hits).all()
g=a.groupby(['graph','het','delay','cat'])
v=g[['pairs','hits','total']].sum()
v['eligible']=g.pairs.agg(lambda a:(a>0).sum())
v['respond']=g.hits.agg(lambda a:(a>0).sum())
v['fraction']=v.hits/v.pairs
v['effect']=v.total/v.pairs
print(v.round(5).to_string())
