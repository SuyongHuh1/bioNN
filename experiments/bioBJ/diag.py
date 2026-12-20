import numpy as np,pandas as pd
a=np.loadtxt('tasks.in',max_rows=16,dtype=int)
tasks=np.loadtxt('tasks.in',skiprows=16,dtype=int)
def H(s):
 u,v=(np.arange(4)>>1)^(s&1),(np.arange(4)&1)^((s>>1)&1)
 return u|v if s&4 else u&v
Y=np.array([H(s)+2*H(s>>3) for s in range(64)])
P=np.zeros((64,6,4))
for s in range(64):
 for j in range(6):
  hit=Y[s]!=Y[s^(1<<j)]
  for x in range(4):
   P[s,j,x]=np.prod([(1+sum(hit&(((np.arange(4)^x)&bit)==0)))/(2+sum(hit)) for bit in (1,2)])
out=[]
for g,s,t,k in tasks:
 h=a[g,s]^t; mask=(h&(1<<np.arange(4)))==0
 for u in np.where(((a[g]^t)&h)==0)[0]:
  bad=mask&(((a[g,u]^t)&(1<<np.arange(4)))>0)
  if not bad.any():continue
  changed=mask&(Y[s]!=Y[u])
  assert not (bad&~changed).any()
  b=P[s,((s^u)&(1<<np.arange(6)))>0]
  out.append([int(s^u).bit_count(),bad.mean()*4/3,(b[:,bad].sum(1)/b[:,mask].sum(1)).mean(),bad.sum()/changed.sum()])
df=pd.DataFrame(out,columns=['bits','random','trace','hidden'])
print(df.groupby('bits').agg({'random':['size','mean'],'trace':'mean','hidden':'mean'}))
