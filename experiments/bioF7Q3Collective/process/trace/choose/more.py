import numpy as np
b=np.fromfile('held.bin',dtype=np.uint8).reshape(500,2,3,21,2,6)
u,z,r,l,h,m=np.moveaxis(b,-1,0)
def ci(v):return '%.2f±%.2f'%(v.mean(),1.96*v.std(ddof=1)/np.sqrt(len(v)))
def score(x):return (x>=3).all(-1).mean(-1)*100
for j in [1,5]:
 g=(m>>j)&1
 x=np.where(g,r,z)
 for i in range(2):
    print(j,i,'vs R by shape',*[ci(v) for v in (score(x)[:,i]-score(r)[:,i]).T])
    print('vs Z',*[ci(v) for v in (score(x)[:,i]-score(z)[:,i]).T])
    print('120 vs R',ci(100*((x[:,i]>=120).mean((1,2,3))-(r[:,i]>=120).mean((1,2,3)))))
    print('vs vote',ci((score(x)[:,i]-score(np.where((m>>1)&1,r,z))[:,i]).mean(1)))
