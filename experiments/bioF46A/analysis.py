import pandas as pd
def load(p):return pd.concat(pd.read_csv(f'{p}{i}.csv') for i in range(8))
a=load('availability');d=load('part')
keys=['seed','r','n','depth']
assert len(a)==4096 and not a.duplicated(keys).any()
assert len(d)==9*(a['count']>=8).sum() and not d.duplicated(keys+['m','task','rev']).any()
assert not d.isna().any().any()
cols=d.columns[7:].tolist()
assert d[cols].min().min()>=0 and d[cols].max().max()<=1
d[cols]*=100
d['later']=d[[f'a{i}' for i in range(1,12)]].mean(axis=1)
d['bound']=50+d.joint
assert ((d.query("task==1").a0-50).abs()<=d.query("task==1").joint+1e-6).all()
q=d.groupby(keys+['m','task']).mean(numeric_only=True).reset_index()
summary=q.groupby(['r','n','depth','m','task'])[cols+['later']].mean()
summary.to_csv('summary.csv')
print('available',a.assign(valid=a['count']>=8).groupby(['r','n','depth']).valid.sum().unstack())
for r in [16,7]:
 z=q[q.r==r]
 print('radius',r)
 print(z[z.m==-1].groupby(['depth','n'])[['r10','r24','r96','active','joint','cue']].mean().round(4))
 print(z[z.m!=-1].groupby(['depth','n','task','m']).a0.mean().unstack(['task','m']).round(4))
 print('role of training',z.groupby(['depth','task','m'])[['r10','r96','joint','active','a0','later']].mean().round(4))
z=q[q.r==16];rows=[]
for k in [1,2,4,8]:
 n=128 if k<8 else 256
 for m in [-1,0,3]:
  field='r96' if m==-1 else 'a0'
  tmp=z[(z.m==m)&(z.depth==k)&(z.task==int(m!=-1))].pivot(index='seed',columns='n',values=field)
  w=(tmp[1024]-tmp[n]).dropna()
  rows.append((k,n,m,len(w),w.mean(),w.mean()-2.866*w.sem(),w.mean()+2.866*w.sem()))
t=pd.DataFrame(rows,columns=['depth','ref','m','pairs','delta','low','high'])
print(t);t.to_csv('contrast.csv',index=False)
print('exploratory split of unsigned modulation versus alignment (pp)')
for r in [16,7]:
 u=d[(d.r==r)&(d.task==1)].copy()
 u['signed']=u.a0-50
 u['pos']=u.joint>0
 u['responsive']=u.r10>0
 print(r,u.groupby(['depth','m'])[['responsive','pos','joint','signed']].mean().round(5))
print('late range radius16 across all sizes, XOR')
u=q[(q.r==16)&(q.task==1)]
v=u.groupby(['depth','m'])[[f'a{i}' for i in range(12)]].mean()
print(v.min(axis=1),v.max(axis=1))
print('B3 depth1 cue contrast, exploratory')
for n in [128,256,512,1024]:
 u=q[(q.r==16)&(q.task==0)&(q.depth==1)&(q.n==n)].pivot(index='seed',columns='m',values='a0')
 print(n,(u[3]-u[0]).mean(),1.96*(u[3]-u[0]).sem())
