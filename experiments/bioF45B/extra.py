import pandas as pd
a=pd.read_csv("long.csv")
for k in (10,24,48,96):print(k,a['first'].between(0,k-1).groupby(a['loc']).mean())
b=pd.read_csv('late.csv')
d=pd.concat(pd.read_csv(f'run{i}.csv') for i in range(8))
assert len(b)==256*3*2*2*12
idx=['seed','loc','task','rev']
assert (b.query('start==2').set_index(idx).acc-d.query('gap==0 and d==0 and m==0').set_index(idx).full).abs().max()==0
print((100*b.groupby(['start','task','loc']).acc.mean()).unstack(['task','loc']))
