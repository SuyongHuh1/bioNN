from bg import fn
import pandas as pd
a=pd.read_csv('../bioBG/follow.csv')
a=a[(a.L==4)].pivot(index=['g','start','target','distance'],columns='budget',values='perfect').reset_index()
assert len(a)==2016
a.to_csv('tasks.csv',index=False)
with open('tasks.in','w') as f:
 for g in range(16):print(*(fn(g,s) for s in range(64)),file=f)
 for row in a.values:print(*map(int,row[:4]),file=f)
