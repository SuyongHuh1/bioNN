import pandas as pd
from pathlib import Path
import numpy as np
frames=[]
for name,n in [('main',200),('control',440),('overlap',440),('weak',120),('noB',220)]:
 f=pd.read_csv(name+'.csv')
 assert len(f)==n and not f.duplicated(['seed','bias','mode']).any(),name
 assert f.drop(columns='partial').notna().all().all()
 assert np.allclose(f['all'],(f.old_after+f.new_after)/2,atol=2e-6)
 assert (f['all']<=1-f.miss+1e-6).all()
 if name in ['control','overlap','noB']:
  for mode in [7,8,9,10]:
   assert (f.query('mode==@mode').hot_added==0).all()
  assert np.allclose(f.query('mode==3').concentration,f.query('mode==9').concentration)
  assert np.allclose(f.query('mode==0').concentration,f.query('mode==10').concentration)
 f['test']=name;frames.append(f)
df=pd.concat(frames)
m=df.groupby(['test','bias','mode']).mean().drop(columns='seed')
m.to_csv('means.csv')
for t,f in df.query('bias==1').groupby('test'):
 a=f.groupby('mode').mean(numeric_only=True)
 print(t,a[['all','concentration','hot1','hot8','hot32','rested','hot_added','final','partial']].round(4).to_string())
c=pd.read_csv('change.csv')
assert len(c)==80 and np.allclose(c[['new_only','old_only','both','neither']].sum(axis=1),1)
c.groupby(['mode','repetitions']).mean().drop(columns='seed').to_csv('change_mean.csv')
print('checks passed')
