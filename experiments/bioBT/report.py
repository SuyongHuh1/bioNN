import pandas as pd,numpy as np
def load(p):return pd.concat([pd.read_csv(f'{p}{i}.csv') for i in range(8)])
a=load('acq');d=load('data')
print(a.success.value_counts())
assert len(a)==480 and len(d)==a.success.sum()*36
assert not d.query('mode==8').everLost.any()
assert d.query('attempts==128 and mode in [5,7]').groupby(['seed','target']).both.nunique().max()==1
x=d.query('attempts==256 and start<2')
print(x.query('mode==0').start.value_counts())
def summarize(x):
 print(x.groupby('mode')[['locked','proposed','accepted','old','new','both','everLost','oldCount','newCount']].mean().round(4).to_string())
summarize(x)
def diff(x,pairs):
 for i,j in pairs:
  y=x.pivot(index=['seed','target'],columns='mode',values='both')
  z=(y[i]-y[j]).groupby(level=0).mean().values
  # cluster weighted by eligible tasks
  h=(y[i]-y[j]).groupby(level=0).agg(['sum','size']).values
  v=h[np.random.default_rng(410).integers(len(z),size=(3000,len(z)))].sum(1)
  print(i,j,round(h[:,0].sum()/h[:,1].sum(),4),np.quantile(v[:,0]/v[:,1],[.025,.975]).round(4))
diff(x,[(1,2),(3,4),(5,6),(5,0),(7,5),(8,0)])
print('128');summarize(d.query('attempts==128 and start<2'))
print('including already solved');summarize(d.query('attempts==256'))
z=load('test');w=load('start')
assert len(w)==480 and len(z)==w.success.sum()*28
v=z.query('attempts==256 and start<2')
print(w.success.sum(),len(v)//7)
print(v.groupby('mode')[['old','new','both','everLost','checks']].mean().round(4).to_string())
print(v[v.everLost==1].groupby('mode').singleRisk.value_counts())
print(v.query('mode==1').firstLoss.value_counts().sort_index().head())
assert not v.query('mode==1 and firstLoss==1').shape[0]
diff(v,[(1,2),(3,4),(5,4),(4,6)])
