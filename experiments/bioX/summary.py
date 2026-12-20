import pandas as pd
d=pd.read_csv("x.csv")
assert len(d)==61*16*7
s=d.groupby(['stage','mode'],sort=False).mean().drop(columns='seed')
s.to_csv('means.csv')
print(s.acc.unstack().loc['base read32 one two other back different_errors A8 B8'.split()])
print(s.loc['different_errors'])
print(d.hit_branches.value_counts())
