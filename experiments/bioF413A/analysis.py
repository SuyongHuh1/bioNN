import numpy as np,pandas as pd
def load(prefix):
 return pd.concat([pd.read_csv(prefix+str(i)+'.csv') for i in range(8)],ignore_index=True)
q=load('seq').sort_values(['seed','gap','rev','step'])
r=load('read')
assert len(q)==1024*4*65 and len(r)==1024*2*10
def stats(d):
 return ' '.join(f'{100*v.mean():.3f}±{196*v.sem():.3f}' for _,v in d.items())
for new in (False,True):
 for gap in [0,8]:
  print('new',new,'gap',gap)
  x=r[(r.gap==gap)&((r.seed>=13000)==new)]
  print('single xor fit test perfect everXor everSingle')
  for m in (0,1,2):
   print(m,stats(x[x.kind.clip(upper=2)==m].groupby('seed').mean().iloc[:,2:]))
  z=q[(q.gap==gap)&((q.seed>=13000)==new)]
  N=512
  V=z[['v'+str(i) for i in range(4)]].to_numpy().reshape(N,2,65,4)/64
  C=z[['c'+str(i) for i in range(4)]].to_numpy().reshape(V.shape)/64
  a=z.a.to_numpy().reshape(N,2,65)[:,:,1:]
  def show(key,*arr):
   print(key,stats(pd.DataFrame({i:v.reshape(N,-1).mean(1) for i,v in enumerate(arr)})))
  show('before final win',V[:,:,0],V[:,:,-1],z.win.to_numpy().reshape(N,2,65)[:,:,-1])
  def sel(arr,index):return np.take_along_axis(arr,index[...,None]^np.arange(4),axis=-1)
  D=sel(np.diff(V,axis=2),a)
  print('order: current, same context, same cue, neither')
  show('delta',*np.moveaxis(D,-1,0))
  show('improve worsen unchanged',D[...,0]>0,D[...,0]<0,D[...,0]==0)
  for k in range(4):
   show('flip lag'+str(k),*np.moveaxis(sel((V-C)[:,:,1+k::4],a[:,:,::4]),-1,0))
  aft=sel(V[:,:,1:],a)
  show('after',*np.moveaxis(aft,-1,0))
  for j in (1,2,3):
   mask=(a[:,:,1::4]^a[:,:,::4])==j
   tmp=sel(np.diff(V,axis=2)[:,:,1::4],a[:,:,::4])[...,0]
   den=mask.sum(axis=(1,2)); vals=(tmp*mask).sum(axis=(1,2))/np.where(den,den,np.nan)
   show('next delta to previous '+str(j),vals)
  # Convert accuracy changes to common orientation (first target),
  # then split output shift by Walsh contrasts in relative coordinates.
  for k in (0,3):
   L=sel((V-C)[:,:,1+k::4],a[:,:,::4])
   u,v,w,t=np.moveaxis(L,-1,0)
   show('bias context cue joint lag'+str(k),(u-v-w+t)/4,(u-v+w-t)/4,(u+v-w-t)/4,(u+v+w+t)/4)
