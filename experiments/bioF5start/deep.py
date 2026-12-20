import pandas as pd
b=pd.concat(pd.read_csv(f'deep_{i}.csv') for i in range(8))
assert len(b)==64*2*2*3*3 and not b.duplicated(['seed','type','rev','cutoff','mode']).any()
assert b.groupby(['seed','type','cutoff','mode']).initial.mean().eq(.5).all()
s=b.groupby(['cutoff','mode'])[['acc','perfect','edits','fallback','fix','guidedfix']].mean()
s['guided']=s.edits-s.fallback
print(s.to_string())
for c in (1,2,3):
 x=b[b.cutoff==c].groupby(['seed','mode']).acc.mean().unstack()*100
 for j in [0,1,50]:
  w=x[2]-(x[j] if j!=50 else 50)
  print(c,j,w.mean(),2.5*w.sem())
