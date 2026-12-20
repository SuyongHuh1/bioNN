import pandas as pd,numpy as np
a=pd.concat([pd.read_csv('follow%d.csv'%d) for d in [4,8,12,20]],ignore_index=True)
rng=np.random.default_rng(1700)
rows=[]
for (b,mode),v in a.groupby(['blocks','mode']):
 c=a[(a['mode']=='adapt')&(a.blocks==b)]
 assert np.array_equal(c[['seed','depth']].values,v[['seed','depth']].values)
 idx=rng.integers(len(v),size=(5000,len(v)))
 def boot(x):return x[idx].sum(axis=1)
 u=boot(v.fix.values-c.fix.values)/boot(v.need.values)
 h=boot(c.damage.values-v.damage.values)/boot(128-v.need.values)
 rows.append([mode,b,*np.quantile(u,[.025,.975]),*np.quantile(h,[.025,.975]),v.nonempty.mean(),v.flips.mean(),v.events.mean()])
out=pd.DataFrame(rows,columns=['mode','blocks','fix_lo','fix_hi','keep_lo','keep_hi','avg_nonempty','avg_flips','avg_attempts'])
print(out.round(4).to_string(index=False))
out.to_csv('paired.csv',index=False)
