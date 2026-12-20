import pandas as pd,numpy as np
x=pd.read_csv('bridge.csv');x['acc']=1-(x.need-x.fix+x.hurt)/128;x['found']=x.pool>0
v=pd.concat([pd.read_csv(f'm{k}.csv') for k in (8,12,20)]).query('step==512 and mode==0')
k=x.query('repair==0 and split==0 and mode==1').merge(v,on=['d','seed','t'],validate='1:1')
assert len(k)==1313
for c in ['need','fix','hurt','edits','exact']:assert (k[c+'_x']==k[c+'_y']).all()
g=x.groupby(['repair','split','mode'])
a=g[['acc','perfect','exact','edits','found','contains']].mean()
a['fix']=g.fix.sum()/g.need.sum();a['keep']=1-g.hurt.sum()/(128*g.size()-g.need.sum())
print(a.round(4).to_string());a.to_csv('bridgeMeans.csv')
print(x.query('mode==2 and repair==1').groupby(['d','split'])[['acc','found','perfect']].mean())
r=pd.concat([pd.read_csv(f'res{i}.csv') for i in range(8)])
print(r.groupby('mode').mean().iloc[:,:12].round(4).to_string())
print(r.groupby('mode')[['MC','xor']].std());r.groupby('mode').mean().to_csv('resMeans.csv')
w=pd.read_csv('val.csv');w['acc']=1-(w.need-w.fix+w.hurt)/128;w['found']=w.pool>0
print(len(w)/24)
b=w.query('mode==2').groupby(['repair','split','rule'])
m=b[['found','contains','pool','acc','perfect','exact','edits']].mean()
m['fix']=b.fix.sum()/b.need.sum();m['keep']=1-b.hurt.sum()/(128*b.size()-b.need.sum())
print(m.round(4).to_string());m.to_csv('valMeans.csv')
print(w.query('repair==1 and rule==0 and mode==2').groupby(['split','d'])[['contains','perfect','exact','acc']].mean())
for k in [0,1]:
 part=w[(w.split==k)&(w.repair==1)&(w.rule==0)]
 y=part.pivot(index=['d','seed','t'],columns='mode',values='acc')
 diff=y[2]-y[0];a=diff.groupby(['d','seed']).agg(['sum','count']).values
 samples=a[np.random.default_rng(1121).integers(len(a),size=(5000,len(a)))].sum(1)
 print('vs no edit',k,diff.mean(),np.quantile(samples[:,0]/samples[:,1],[.025,.975]))
c=pd.concat([pd.read_csv(f'clamp{i}.csv') for i in range(8)])
print(c.groupby('mode').mean().iloc[:,:12].round(4).to_string());c.groupby('mode').mean().to_csv('clampMeans.csv')
for ds in [r,c]:
 for k in ['MC','xor']:
  z=ds.pivot(index='seed',columns='mode',values=k)
  x=z.sorn-z.static
  print(k,x.mean(),np.quantile(np.random.default_rng(714).choice(x,(10000,len(x))).mean(1),[.025,.975]))
assert len(w)==1335*24
print('new holdout',w.query('repair==1 and split==0 and mode==2 and rule==0')[['perfect','exact','contains']].sum())
