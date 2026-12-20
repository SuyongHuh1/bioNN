import pandas as pd
a=pd.concat([pd.read_csv(f'p{d}.csv') for d in [1,4,8,12,20]])
assert len(a)==1600
for keys in [['kind'],['kind','lesion']]:
 t=a.groupby(keys).sum(numeric_only=True)
 t['common_fraction']=t.common/t.power
 t['novel_fraction']=t.newsignal/t.az
 t['mass_ratio']=t.az/t.ay
 print(t[['common_fraction','novel_fraction','mass_ratio','ayhit','azhit']].to_string())
