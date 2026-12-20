import pandas as pd,numpy as np
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
def ci(v,k=1.96):
 v=v.groupby(level='seed').mean().dropna()
 h=k*v.sem();return len(v),np.round([v.mean(),v.mean()-h,v.mean()+h],4)
key=['seed','type','rev']
x=read('main');p=read('probe')
assert len(x)==2560 and not x.duplicated(key+['mode']).any() and x.groupby(key)[['A','init','B0','edA','errA']].nunique().max().max()==1
assert (p.groupby(key+['row']).size()==24).all()
assert (x['remain']<=x.n).all() and (x.zeroAB<=x.errA+x.errB).all()
assert x.groupby(['seed','type','mode']).init.sum().eq(15).all()
x['both']=100*((x.AB==15)&(x.B==15))
x['kept']=(x.A & x.AB).map(int.bit_count)*25
for j in ['A','AB','B','B0','init']:x[j]=x[j].map(int.bit_count)*25
x['joint']=(x.AB+x.B)/2
t=x.groupby('mode').mean()
t['remainPct']=100*t.remain/t.n;t['retainPct']=100*t.kept/t.A
print(t[['init','A','AB','B0','B','joint','both','edB','errB','remainPct','retainPct']].round(3).to_string());t.to_csv('summary.csv')
b=x.groupby(['seed','mode']).mean()
for i,j in [(1,0),(1,2),(3,0),(3,4),(1,3),(2,0)]:
 d=b.xs(i,level=1)-b.xs(j,level=1)
 print(i,j,'AB',ci(d.AB,2.64 if i==1 and j in [0,2] else 1.96),'B',ci(d.B,2.64 if i==1 and j in [0,2] else 1.96),'joint',ci(d.joint))
print('probe',len(p),len(p.drop_duplicates(key+['row','q'])),p.harm.sum(),p.fix.sum())
def auc(p,col,goal,groups,k):
 g=p.groupby(groups)
 h=g[goal].transform('sum');n=g[goal].transform('size')
 r=g[col].rank()
 z=pd.DataFrame({'u':p[goal]*(r-(h+1)/2),'n':p[goal]*(n-h)})
 w=z.groupby([p[c] for c in groups]).sum()
 y=(w.u/w.n.replace(0,np.nan)).dropna()
 print(col,goal,'groups',len(y),'auc',ci(y,k))
grp=key+['row']
auc(p,'history','harm',grp,2.64)
auc(p,'history','fix',grp,1.96)
p['bin']=np.floor(np.log2(p.bscore))
auc(p,'history','harm',grp+['bin'],1.96)
p['safe']=p.fix*(1-p.harm)
print(p.groupby(p.history>0)[['harm','fix','safe']].agg(['size','mean']).round(4))
print('perfect A',x[x.A==100].groupby('mode')[['AB','B','joint']].mean())
print('posthoc')
print(pd.crosstab(p.fix,p.harm))
p['weight']=1/(1+p.history*2**(-1/64))
for k in ['harm','fix','safe']:
 print(k,'all',p[k].mean(),'remaining mass',sum(p[k]*p.weight)/p[k].sum())
print('mean weight',p.weight.mean())
print('perfect n',len(x.query('mode==0 and A==100')))
