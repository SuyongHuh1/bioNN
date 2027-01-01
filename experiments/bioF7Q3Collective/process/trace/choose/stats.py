import numpy as np,sys,json
dev=sys.argv[1]=='dev'
n=100 if dev else 500
d=np.loadtxt(sys.argv[1]+'.csv',delimiter=',').reshape(n,2,3,21,2,16)
for i,vals in enumerate([np.arange(n)+(30001 if dev else 30101),[24,36],[0,1,2],range(21)]):
 assert np.all(np.moveaxis(d[...,i],i,-1)==vals)
assert np.all(d[...,0,4]==2) and np.all(d[...,1,4]==np.array([5,5,4])[:,None])
u,z,r,l,h=np.moveaxis(d[...,5:10],-1,0)
assert np.all(l>=np.maximum(u,z)) and np.all(h>=np.maximum(u,r))
def score(x):
 return (x>=3).all(-1).mean(-1)*100
def select(key):
 j,t,sign=key
 m=sign*(d[...,10+j]-t)>0
 return np.where(m,r,z),m
names=['margin','vote','cosine','stable','gapdiff','mindiff']
if dev:
 settings={}
 for j,grid in enumerate([[.1,.25,.5,.75,1,1.5,2,3],[.5,1.5,2.5,3.5,4.5,5.5],[.01,.1,.25,.5,.75,.9],[.5],[-.5,-.25,0,.1,.25,.5,1],[-.5,-.25,0,.1,.25,.5,1]]):
    best=(-1,-1)
    for t in grid:
        for sign in [-1,1]:
            key=[j,t,sign]; x,m=select(key)
            rank=(score(x)[:,0].mean(),-m[:,0].mean())
            if rank>best:best=rank;settings[names[j]]=key
    print(names[j],best,settings[names[j]])
 settings['chosen']=max(settings.values(),key=lambda k:(score(select(k)[0])[:,0].mean(),-select(k)[1][:,0].mean()))
 with open('freeze.json','w') as f:json.dump(settings,f)
else:settings=json.load(open('freeze.json'))
a={'U':(u,None),'Z':(z,None),'R':(r,None),'OR':(np.maximum(z,r),None),'ORu':(np.maximum.reduce([u,z,r]),None),'stepZ':(l,None),'stepOR':(np.maximum(l,h),None)}
for k,v in settings.items():a[k]=select(v)
def ci(x):return '%.2f±%.2f'%(x.mean(),1.96*x.std(ddof=1)/np.sqrt(n))
for m in range(2):
 print('role',24+12*m,'pair0 pair1 pair2 pooled one run120 useR pair-Z pair-R')
 for k,(x,g) in a.items():
    p=score(x)[:,m]
    print(k,*['%.2f'%v for v in [*p.mean(0),p.mean(),100*(x[:,m]>=3).mean(),100*(x[:,m]>=120).mean(),100*g[:,m].mean() if g is not None else -1]],*[ci((p-score(b)[:,m]).mean(1)) for b in (z,r)])
 for k in ['chosen','margin','mindiff']:
    x,g=a[k]
    for b in (z,r):
        print(k,'vs','Z' if b is z else 'R',*[ci(v) for v in (score(x)[:,m]-score(b)[:,m]).T])
    print('calls',100*g[:,m].mean((0,2,3)))
