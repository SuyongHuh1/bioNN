import pandas as pd
def read(prefix):
 x=pd.concat(pd.read_csv(prefix+str(i)+'.csv') for i in range(8))
 x['acc']=x.end.map(lambda u:bin(u).count('1'))/4
 x['initial']=x.init.map(lambda u:bin(u).count('1'))/4
 x['net']=x['fix']+x.gain-x.loss
 assert (x.net==4*(x.acc-x.initial)).all()
 assert (x.ever==(x.end==15)).all()
 return x
x=read("part")
idx=['seed','type','rev']
assert len(x)==1536 and not x.duplicated(idx+['rule']).any()
old=x.query("seed<18200").set_index(idx)
v=pd.read_csv('previous.csv').set_index(idx)
for m,n in [('initial','initial'),('acc','acc'),('edits','edits'),('fb','fallback'),('fix','fix'),('gfix','guidedfix')]:
 assert (old[m]-v[n]).abs().max()==0
print('previous reproduced')
cols=['errors','edits','fb','fix','loss','gain','again','clean','ever','distinct','undo','net']
print(old[cols].sum())
b=x.query('seed>=18200').copy()
print(b.groupby('rule')[cols].sum().to_string())
print(b.groupby(['rule','type'])[['initial','acc','ever','net','fix','clean','loss']].mean().to_string())
print(b.groupby('rule').acc.mean())
w=b.groupby(['seed','rule']).acc.mean().unstack()*100
for i,j in [(1,0),(2,0),(3,0),(2,4)]:
 a=w[i]-w[j]
 print(i,j,a.mean(),2.5*a.sem(),(a>0).sum(),(a<0).sum())
z=pd.concat(pd.read_csv('diag'+str(i)+'.csv') for i in range(8))
assert len(z)==1536 and (z.safe<=z['fix']).all()
print(z.groupby(['rule','cat']).size().unstack(fill_value=0))
print(z.groupby('rule')[['num','fix','safe']].sum())
for u in [x.query('seed<18200'),x.query('seed>=18200 and rule==0')]:
 print('fix concentration',u['fix'].gt(0).sum(),u['fix'].nlargest(10).sum(),u['fix'].max())
