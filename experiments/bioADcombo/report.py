import numpy as np,pandas as pd
a=pd.concat([pd.read_csv(f'ad{i}.csv') for i in range(8)],ignore_index=True)
assert len(a)==512*4*6 and not a.duplicated(['D','r','mode']).any()
assert (a.transfer<=a.possible).all()
assert (a.groupby(['D','r'])[['A','B','C']].nunique()==1).all().all()
a.loc[a["mode"]<2,["aux","joint","afterB"]]=np.nan
cols='codes loss possible transfer cright main aright aux joint after afterB afterCpossible'.split()
m=a.groupby(['D','mode'])[cols].mean()
print(m.round(3).to_string());m.to_csv('summary.csv')
print(a.groupby('mode')[cols].mean().round(4).to_string())
print(a.groupby('D').draws.describe())
res=[]
for d in [0,4,8,16,32]:
 b=a if not d else a[a.D==d]
 t=b.pivot(index=['D','r'],columns='mode',values=cols)
 for i,j in [(3,2),(5,4),(5,3),(5,0),(5,1),(3,0),(4,2),(4,0)]:
  for c in ['main','transfer','possible','after','joint','loss','codes','aright','cright','afterCpossible']:
   if c=='joint' and j<2:continue
   x=(t[c,i]-t[c,j]).values
   if c in ['loss','codes','aright','cright']:
    lo,hi=x.mean()+np.array([-1,1])*1.96*x.std(ddof=1)/len(x)**.5
   else:
    win=(x==1).sum();lose=(x==-1).sum()
    n=len(x)
    sam=np.random.default_rng(109).multinomial(n,[win/n,lose/n,1-(win+lose)/n],10000)
    lo,hi=np.quantile((sam[:,0]-sam[:,1])/n,[.025,.975])
   res.append([d,i,j,c,x.mean(),lo,hi])
out=pd.DataFrame(res,columns=['D','i','j','metric','delta','lo','hi'])
out.to_csv('contrasts.csv',index=False)
print(out.query("D==0 and ((i==5 and j in [3,0]) or (i==3 and j==2))").round(4).to_string(index=False))
b=pd.concat([pd.read_csv(f'probe{i}.csv') for i in range(8)],ignore_index=True)
assert len(b)==6144
q=a.merge(b,on=['D','r','mode'],validate='1:1')
assert len(q)==6144 and (q.main_x==q.main_y).all() and (q.transfer_x==q.transfer_y).all()
print(b[b['mode']==0].groupby('D')[['c0','c1','ct','ok0','ok1','okt','initialA','trainedA','main','oracle','randomEnd']].mean().round(4).to_string())
g=b.groupby(['D','mode']).mean();g.to_csv('probeSummary.csv')
for m in [3,5]:
 x=b[b['mode']==m].sum()
 print(m,x[['nB','worseA','betterA','perfectA','lostA','nA','worseB','betterB','perfectB','lostB']].to_dict())
 print('share of lost A and B',x.lostA/x.perfectA,x.lostB/x.perfectB)
print(a.groupby('mode')[['main','joint','transfer','possible','aux']].sum(min_count=1))
