import pandas as pd, numpy as np,glob
def read(p):return pd.concat([pd.read_csv(f) for f in sorted(glob.glob(p))],ignore_index=True)
rng=np.random.default_rng(365)
out=[]
for q in [2,3]:
 a=read('f%d_*.csv'%q)
 b=read('c%d_*.csv'%q)
 c=a[a['mode']=='free'].merge(b,on=['seed','d','task','need','queries'],validate='one_to_one')
 assert len(c)==len(b)==len(a)//7
 for t,x in c.groupby('task'):
  y=(x.fix_x-x.damage_x-x.fix_y+x.damage_y).values/128
  err=lambda f,h:1-(x.need-f+h).mean()/128
  out.append([q,t,len(x),err(x.fix_x,x.damage_x),err(x.fix_y,x.damage_y),y.mean(),*np.quantile(rng.choice(y,(5000,len(y))).mean(1),[.025,.975])])
a=pd.DataFrame(out,columns=['threshold','task','n','local','cross','difference','lo','hi'])
a.to_csv('matched.csv',index=False)
print(a.round(5).to_string(index=False))
