import numpy as np, csv
from pathlib import Path
seeds=range(35000,35128)
n=len(seeds)
rng=[np.random.default_rng(i) for i in seeds]
def stack(f):return np.stack([f(g) for g in rng])
x=stack(lambda g:g.choice([-1.,1.],(16,31)))
y=stack(lambda g:g.choice([-1.,1.],16))
order=stack(lambda g:np.concatenate([g.permutation(8)+p for p in [0,8] for _ in range(16)]))
idx=np.arange(n)
assert np.all(np.sum((x[:,:,None,:]==x[:,None,:,:]).all(-1),axis=(1,2))==16)
def rows(fn,header,arr):
 with open(Path('small')/fn,'x') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(arr)
records=[]
def train(name,model):
 def assess(j):
  return np.sum(model.predict(x[:,j:j+8,:])==y[:,j:j+8],axis=1)
 for t,col in enumerate(order.T):
  model.fit(x[idx,col],y[idx,col])
  if t==127:
   initial=assess(0);pre=assess(8);stable=initial==8
   model.boundary()
  if t>=128:
   a=assess(0);stable &= a==8
 b=assess(8)
 records.extend(zip(seeds,[name]*n,initial,pre,a,b,stable.astype(int),(stable&(b==8)).astype(int)))
class Base:
 def boundary(self):pass
 def predict(self,X):return np.where(np.einsum('sij,sj->si',X,self.w)>0,1,-1)
h0=stack(lambda g:g.choice([-1.,1.],31))
class BPI(Base):
 def __init__(self,r2):self.r2=r2;self.h=h0.copy();self.w=np.sign(self.h)
 def fit(self,X,Y):
  z=X*Y[:,None];u=z*self.w;I=u.sum(1,keepdims=True)
  self.h+=2*z*((I<0)|((I==1)&(u>0)&self.r2))
  self.w=np.sign(self.h)
  assert np.all(self.h%2==1)
for name in ['SP','BPI']:train(name,BPI(name=='BPI'))
perm=stack(lambda g:g.permutation(31))
class SI(Base):
 def __init__(self,mode):
  self.mode=mode;self.w=np.zeros_like(h0);self.omega=self.w.copy();self.ref=self.w.copy();self.imp=self.w.copy()
 def fit(self,X,Y):
  z=X*Y[:,None]
  grad=-z/(1+np.exp((z*self.w).sum(1,keepdims=True)))
  dw=-.05*(grad+2*self.imp*(self.w-self.ref))
  self.omega-=grad*dw;self.w+=dw
  assert np.isfinite(self.w).all()
 def boundary(self):
  self.ref=self.w.copy()
  if self.mode!='SGD':self.imp=self.omega/(self.w**2+.1)
  if self.mode=='shuffle':self.imp=np.take_along_axis(self.imp,perm,axis=1)
for name in ['SGD','SI','shuffle']:train(name,SI(name))
# Current-driven discrete LIF, reset on spike. Feedback from positive and negative output errors.
wh=stack(lambda g:g.normal(.01,.20,(16,31)))
wo=stack(lambda g:g.normal(.02,.18,16))
fb=stack(lambda g:g.normal(0,.3,(2,16)))
class SNN(Base):
 def __init__(self,arm):
  self.M='M' in arm;self.C='C' in arm;self.Q=arm=='MC16'
  self.w=[self.quant(w) for w in (wh,wo[:,None,:])]
  self.ref=[w.copy() for w in self.w];self.m=[np.zeros_like(w) for w in self.w]
 def quant(self,a):
  if self.Q:return np.clip(np.rint(a*4096),-32768,32767)/4096
  return a.copy()
 def predict(self,X):
  inp=(X>0).astype(float)
  ih=np.einsum('sij,skj->sik',inp,self.w[0]);v=np.zeros_like(ih)
  o=np.zeros(ih.shape[:2]);count=o.copy()
  for _ in range(8):
   v=.75*v+ih;sp=(v>=1);v[sp]=0
   o=.75*o+np.einsum('sij,sj->si',sp,self.w[1][:,0])
   out=o>=1;count+=out;o[out]=0
  return np.where(count>=4,1,-1)
 def fit(self,X,Y):
  inp=(X>0).astype(float);v=np.zeros((n,16));o=np.zeros((n,1))
  uh=v.copy();uo=o.copy();hc=v.copy();oc=o.copy()
  for _ in range(8):
   ih=np.einsum('sij,sj->si',self.w[0],inp);v=.75*v+ih
   sp=(v>=1).astype(float);v[sp>0]=0;hc+=sp
   io=np.einsum('sij,sj->si',self.w[1],sp);o=.75*o+io
   out=(o>=1).astype(float);o[out>0]=0;oc+=out
   err=out-(Y[:,None]>0)
   uo+=err;uh+=(err>0)*fb[:,0]-(err<0)*fb[:,1]
   for j,(pre,post,current,u) in enumerate(((inp,sp,ih,uh),(sp,out,io,uo))):
    w=self.w[j];d=.003*(u*((current>=-.5)&(current<=2)))[:,:,None]*pre[:,None,:]
    if self.C:
     d+=.02*(w-self.ref[j])*post[:,:,None]
     self.ref[j]=self.quant(self.ref[j]+(w-self.ref[j])/128)
    if self.M:d*=np.exp(-np.abs(w*self.m[j]))
    self.w[j]=self.quant(w-d)
  if self.M:
   for j,(pre,post) in enumerate(((8*inp,hc),(hc,oc))):
    self.m[j]=self.quant(np.clip(self.m[j]+.0625*(post[:,:,None]>=3)-.015625*(pre[:,None,:]>=3),0,4))
  assert all(np.isfinite(w).all() for w in self.w)
for name in ['E','M','C','MC','MC16']:train(name,SNN(name))
rows('task.csv','seed arm initial pre a b stable perfect',records)
rec=[];chip=[]
for s,g in zip(seeds,rng):
 target,novel=g.choice([-1.,1.],(2,256));X=g.choice([-1.,1.],(384,256))
 repeat=np.r_[g.random(256)<.125,np.zeros(128,bool)];X[repeat]=target
 short=np.zeros(256);gate=[]
 for p in X:
  gate.append(short@p/256>.05);short+=(p-short)/8
 gate=np.array(gate)
 for name,keep in [('all',np.ones(384,bool)),('random',g.permutation(gate)),('recall',gate)]:
  long=np.zeros(256)
  for p in X[keep]:long+=(p-long)/32
  rec.append((s,name,repeat.sum(),keep.sum(),(repeat&keep).sum(),long@target/256,long@novel/256))
 arrivals=g.random(128)<.5
 for stop in (0,1):
  for drift in (0,1):
   w=0.;snap=[]
   for t in range(192):
    if t<128 and arrivals[t] and (not stop or t<64):w+=.08 if t<64 else -.08
    w=np.clip(w+drift*(.01 if w>=.5 else -.01),0,1)
    if t%64==63:snap.append(w)
   chip.append((s,stop,drift,*snap,int(w>=.5)))
rows('recall.csv','seed arm repeats writes hits target novel',rec)
rows('chip.csv','seed stop drift high reverse end retained',chip)
