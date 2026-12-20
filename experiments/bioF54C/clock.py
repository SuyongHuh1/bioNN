import numpy as np
rng=np.random.default_rng(4190)
for rates in [[1,1,1,1],[1,.5,.25,.125],[.001,.002,.007,0]]:
 c=np.array(rates,float)
 t=rng.exponential(size=(200000,len(c)))/np.where(c>0,c,np.inf)
 t[:,c==0]=np.inf
 p=np.bincount(t.argmin(1),minlength=len(c))/len(t)
 print(c,'expected',c/c.sum(),'observed',p,'max error',abs(p-c/c.sum()).max())
