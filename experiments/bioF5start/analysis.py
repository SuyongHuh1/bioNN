import pandas as pd
def load(p):return pd.concat(pd.read_csv(p+str(i)+'.csv') for i in range(8))
a=load('bc')
assert len(a)==64*34
a['eff']=1000*a.r24*16
z=a.groupby(['d','type','home']).mean(numeric_only=True)
z.eff/=z.spikes
z.to_csv('geometry.csv')
print(z[['hops','r10','r24','cells','spikes','eff','injured','joint']].round(4).to_string())
b=load('f5_')
assert len(b)==64*2*2*2*2*3 and not b.duplicated(list(b.columns[:6])).any() and not b.isna().any().any()
assert b.groupby(['seed','type','home','d','rev']).initial.nunique().max()==1
assert b.groupby(['seed','type','home','d','mode']).initial.mean().eq(.5).all()
assert (b['fix']<=b.edits).all()
for group in [['d','mode'],['d','home','mode'],['d','type','home','mode']]:
 z=b.groupby(group)[['initial','acc32','acc','perfect','edits','fallback','fix']].mean()
 z['fb_rate']=z.fallback/z.edits;z['fix_rate']=z['fix']/z.edits
 print(z.round(5).to_string())
z.to_csv('score.csv')
for d in [2,4]:
 x=b[b.d==d].groupby(['seed','mode']).acc.mean().unstack()*100
 for k in [1,0,50]:
  delta=x[2]-(x[k] if k!=50 else 50)
  print(d,k,delta.mean(),2.64*delta.sem())
