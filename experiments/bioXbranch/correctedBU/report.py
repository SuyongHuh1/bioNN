import pandas as pd,numpy as np
def load(p):return pd.concat([pd.read_csv(f'{p}{i}.csv') for i in range(8)])
a=load('acq');d=load('data')
assert len(a)==480 and d.groupby(['seed','target']).size().eq(8).all()
print(len(a),a.success.sum(),len(d)//8)
print('lateMismatch',d.lateMismatch.sum())
assert d[d['mode'].isin([3,4,6,7])].everLost.sum()==0
s=a[a.success==1].sum()
print('occupancy',s.occupied/s.success/768,'sensitivity rate',s.sens/s.success/144,'harm|sensitive',s.overlap/s.sens,'harm|other',(s.harm-s.overlap)/(s.success*144-s.sens),'recall',s.overlap/s.harm)
print(d.groupby('mode').mean().round(4).to_string())
def diff(d,pairs):
 for i,j in pairs:
  y=d.pivot(index=['seed','target'],columns='mode',values='both')
  h=(y[i]-y[j]).groupby(level=0).agg(['sum','size']).values
  v=h[np.random.default_rng(410).integers(len(h),size=(3000,len(h)))].sum(1)
  print(i,j,round(h[:,0].sum()/h[:,1].sum(),4),np.quantile(v[:,0]/v[:,1],[.025,.975]).round(4))
diff(d,[(1,2),(1,0),(4,5),(4,3),(4,6),(7,4)])
def stream(p):
 s=load(p);assert len(s)==(2880 if p=="stream" else 5760)
 s['accuracy']=s.late/s.n
 v=s.groupby(['mode','n'])
 m=v[['full','accuracy','all','occupancy','checks']].mean()
 m['retention']=v.stableLearned.sum()/v.learned.sum()
 print(p,m.round(4).to_string())
 print('new',v.learned.mean().unstack().diff(axis=1).div([2,2,4,8]))
stream('stream')
stream('extra')
s=load('extra').query('n==16')
for col in ['late','all']:
 t=s.pivot(index='seed',columns='mode',values=col)
 for j in [1,3]:
  a=(t[4]-t[j]).values/(16 if col=='late' else 1)
  print(col,j,a.mean(),np.quantile(np.random.default_rng(8).choice(a,(5000,240)).mean(1),[.025,.975]))
