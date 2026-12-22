import csv,glob,numpy as np,collections
skip=set();data={};keys=collections.defaultdict(list)
for f in sorted(glob.glob('raw/*.csv')):
 it=csv.reader(open(f))
 for row in it:
  tag,s,*x=row;s=int(s)
  if tag=='SKIP':skip.add(s);continue
  if tag=='K':
   i,*slots=map(int,x)
   assert i not in keys[s] and len(set(slots))==4
   keys[s].append(i);continue
  assert tag=='H'
  v,h,t,u,a,w,b=map(int,x)
  k=s,v,h,t,u,a
  assert k not in data and len(keys[s])==8
  z=np.array([next(it) for _ in range(48)],dtype=int).reshape(8,6,25)
  assert (z[:,:,0]==np.array(keys[s])[:,None]).all() and (z[:,:,1]==[0,1,2,4,8,15]).all()
  data[k]=(w,b,z[:,:,2:])
seeds=sorted(set(range(89000,89064))-skip)
stages=[(-1,0),(0,64),(0,128),(1,64),(1,128)]
order=[(s,v,h,t,u,a) for s in seeds for v in range(2) for h,t in stages for u in range(2) for a in range(4)]
assert set(order)==set(data)
shape=(len(seeds),2,5,2,4)
w,b,z=zip(*(data[k] for k in order))
w=np.array(w).reshape(shape);b=np.array(b).reshape(shape)>0
assert (w==w[:,:,:,:1,:1]).all()
z=np.array(z).reshape(shape+(8,6,23))
ans=z[...,0]>0;d=z[...,1:]
match=ans==b[...,None,None]
target=np.array([[0,1,1,0],[1,0,0,1]])[None,:,None,None,:]
good=b==target
pulse=d[...,0,:]
assert not pulse[...,:8].any() and (pulse[...,8]==1).all()
assert (d>=0).all() and (d<=512).all()
recover=np.zeros(pulse.shape[:-1],int)
for t in range(11,22):
 hit=~pulse[...,t-2:t+1].any(axis=-1)
 assert not pulse[hit,t+1:].any()
 recover[(recover==0)&hit]=t
print('seeds',len(seeds),'skip',sorted(skip),'cases',match.size)
print('P first recovery tick (0 censored)',np.bincount(recover.ravel(),minlength=22))
print('S all stable G changes, S any changes G stable',((match[...,1:5].all(-1))&~match[...,5]).sum(),((~match[...,1:5].all(-1))&match[...,5]).sum())
def avg(x):return x.mean(axis=tuple(range(4,x.ndim)))
metrics={'correct':avg(good)*100,'constant':(b==b[...,:1]).all(-1)*100,'writes':avg(w)}
for label,sl in [('P',slice(0,1)),('S',slice(1,5)),('G',slice(5,6))]:
 for name,y in [('state',~d[...,-3:].any(-1)),('bit',match),('both',match&good[...,None,None]),('active',d.any(-1))]:
  metrics[label+name]=100*avg(y[...,sl])
 metrics[label+'last']=avg(d[...,sl,-1])
metrics['break']=100*avg(match[...,1:5].all(-1)&~match[...,5])
metrics['restore']=100*avg(~match[...,1:5].all(-1)&match[...,5])
for t in range(8,22):metrics['P'+str(t)]=avg(pulse[...,t])
def band(d):
 m=d.mean();e=3.5*d.std(ddof=1)/np.sqrt(len(d));nz=np.count_nonzero(abs(d)>1e-10)
 return [round(v,6) for v in (m,m-e,m+e)]+[int(nz),'desc' if nz<10 or len(d)<32 else '+' if m>e else '-' if m< -e else '?']
with open('results.csv','x') as f,open('byseed.csv','x') as g:
 out=csv.writer(f);raw=csv.writer(g)
 out.writerow('metric step initial trained other trainedDelta otherDelta diff low high nz verdict trainA_diff trainB_diff'.split())
 raw.writerow('metric step seed initial trained other diff'.split())
 for name,x in metrics.items():
  y=x.mean(1)
  for t in [1,2]:
   ini=y[:,0,:].mean(1)
   train=(y[:,t,0]+y[:,t+2,1])/2
   other=(y[:,t,1]+y[:,t+2,0])/2
   da=(y[:,t,0]-y[:,0,0])-(y[:,t,1]-y[:,0,1])
   db=(y[:,t+2,1]-y[:,0,1])-(y[:,t+2,0]-y[:,0,0])
   assert np.allclose((da+db)/2,train-other)
   out.writerow([name,64*t,*[round(a.mean(),6) for a in [ini,train,other,train-ini,other-ini]],*band(train-other),round(da.mean(),6),round(db.mean(),6)])
   raw.writerows([name,64*t,*r] for r in zip(seeds,ini,train,other,train-other))
