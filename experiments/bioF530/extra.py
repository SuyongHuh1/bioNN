import pandas as pd
def read(p):
 x=pd.concat([pd.read_csv(p+str(i)+'.csv') for i in range(8)])
 assert not x.duplicated(['seed','type','a','kind','end']).any()
 return x.pivot(index=['seed','type','a'],columns=['end','kind'])
x=read('data');u=read('up')
assert len(x)==len(u)==512 and not u.isna().any().any()
prior=pd.read_csv('prior.csv').set_index(['seed','type','a'])
df=pd.DataFrame({'empty':prior.cat==0,'same4':x.init[14,0]==x.init[22,0],'samerow':x.rev[14,0]==x.rev[22,0]})
for t in [14,22]:
 for k in [0,1]:
  assert (x.safe[t,k]==u.safe[t,1-k]).all()
 for k,name in enumerate(['boost','cut','same','different']):df[name+str(t)]=u.safe[t,k]>0
 df['single'+str(t)]=(u.safe[t,0]+u.safe[t,1])>0
 df['pair'+str(t)]=(u.safe[t,2]+u.safe[t,3])>0
 df['onlypair'+str(t)]=df['pair'+str(t)]&~df['single'+str(t)]
 df['onlypairfix'+str(t)]=df['pair'+str(t)]&(u['fix'][t,0]+u['fix'][t,1]==0)
 df['any'+str(t)]=df['pair'+str(t)]|df['single'+str(t)]
 df['perfect'+str(t)]=u.perfect[t].sum(axis=1)>0
 print('end',t,'uniform pair safe prob',((u.safe[t,2]+u.safe[t,3])/(u.total[t,2]+u.total[t,3])).mean())
df['any14']|=((x.safe[14,2]+x.safe[14,3])>0)
df['twoOnly']=df.any14&~df.single14
df['cutPair']=((x.safe[14,2]+x.safe[14,3])>0)
df['perfect14']|=x.perfect[14].sum(axis=1)>0
print(pd.concat([i.sum() for i in [df,df[df['empty']],df[df.same4],df[df.same4&df['empty']]]],axis=1))
print(df.groupby('type').sum().T)
print('same4',pd.crosstab(df[df.same4].single14,df[df.same4].single22))
print('unique nets pair only',len(df[df.twoOnly].groupby(['seed','type'])))
df.to_csv('extended.csv')
for k in [2,3]:
 print('random boost kind',k, (u.safe[14,k]/u.total[14,k]).mean())
print('matched pair 392',pd.crosstab(df[df.same4].pair14,df[df.same4].pair22))
print('strong cases')
for ix in df[df.onlypairfix14 & df['empty'] & ~df.same14].index[:4]:
 print(ix, [int(u[m].loc[ix,(14,3)]) for m in ['q','r','init','mask','rev','safe']])
