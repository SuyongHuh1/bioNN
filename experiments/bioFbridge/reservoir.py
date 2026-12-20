import numpy as np,pandas as pd
def make(mode,s):
 rng=np.random.default_rng(72000+s)
 if mode in ('local','loop'):
  ids=np.arange(128);src=[];sgn=np.ones(128);th=np.zeros(128)
  for i in range(0,128,16):
   sgn[rng.choice(ids[i:i+16],2,False)]=-1
   th[i:i+16]=rng.permutation([2,4]*8) if mode=='local' else 3
  for i in ids:
   d=abs(ids-i);q=ids[(d>0)&(np.minimum(d,128-d)<=16)] if mode=='local' else ids[(ids//16)==(i//16-1)%8]
   src.append(rng.choice(q,8,False))
  src=np.array(src);delay=np.full_like(src,1) if mode=='local' else rng.integers(0,3,src.shape)
  sig=sgn[src];cue=rng.permutation([0,1]*8)
  def step(z,u,adapt=False):
   v=((z[delay,src]*sig).sum(1)>=th).astype(float);v[:16]=cue==u
   return np.stack((v,z[0],z[1]))
  return step,1024
 e=107;i=21
 def norm(w):return w/w.sum(1,keepdims=True)
 a=rng.random((e,e));mask=(rng.random(a.shape)<10/(e-1));np.fill_diagonal(mask,False)
 assert mask.any(1).all()
 a=norm(a*mask);b=norm(rng.random((e,i)));c=norm(rng.random((i,e)))
 th=rng.random(e)*.5;ti=rng.random(i)
 inp=np.zeros((2,e));inp[0,:5]=1;inp[1,5:10]=1
 ix,jx=np.nonzero(mask)
 def step(z,u,adapt=False):
  x,y=z[0,:e],z[0,e:]
  v=(a@x-b@y+inp[u]>th).astype(float);q=(c@x>ti)
  if adapt and mode!='static':
   th[:]+=.001*(v-10/e)
   if mode=='sorn':
    a[ix,jx]=np.maximum(0,a[ix,jx]+.001*(v[ix]*x[jx]-x[ix]*v[jx]))
    a[:]/=a.sum(1,keepdims=True)
  return np.stack((np.concatenate((v,q)),z[0],z[1]))
 return step,len(ix)+2*e*i
def score(mode,s):
 rng=np.random.default_rng(32000+s);seq=rng.integers(0,2,11100);step,edges=make(mode,s)
 z=np.zeros((3,128));states=[];dmg=[]
 for k,u in enumerate(seq):
  z=step(z,u,k<6000)
  if k>=6100:states.append(z[0])
  if k>=9200 and k<10800 and k%50==0:
   a=z.copy();b=z.copy()
   j=rng.integers(16,128);b[0,j]=1-b[0,j];row=[]
   for inp in seq[k+1:k+4]:
    a=step(a,inp);b=step(b,inp);row.append(abs(a[0]-b[0]).sum())
   dmg.append(row)
 X=np.array(states);Y=np.column_stack([seq[6100-l:11100-l] for l in range(1,33)]+[seq[6099:11099]^seq[6098:11098]])
 X-=X[:3000].mean(0);P=X[3000:]@np.linalg.solve(X[:3000].T@X[:3000]+1e-4*np.eye(128),X[:3000].T@(Y[:3000]-.5))
 P-=P.mean(0);T=Y[3000:]-Y[3000:].mean(0);r=(P*T).sum(0)**2/np.maximum(1e-15,(P*P).sum(0)*(T*T).sum(0))
 return [s,mode,edges,np.mean(states),*np.mean(dmg,0),r[:-1].sum(),r[-1],*r[:-1]]
if __name__=='__main__':
 import sys
 rows=[score(m,s) for s in range(int(sys.argv[1]),16,8) for m in ['local','loop','static','ip','sorn']]
 pd.DataFrame(rows,columns=['seed','mode','edges','active','h1','h2','h3','MC','xor']+[str(i) for i in range(1,33)]).to_csv('res'+sys.argv[1]+'.csv',index=False)
