import pandas as pd
def load(k):
 a=pd.concat([pd.read_csv(f'{k}{i}.csv') for i in range(8)])
 return a.query("feature=='XPproduct' and seed>=14000").groupby(['gap','seed']).transferDrop.mean()*100
x=pd.DataFrame({k:load(k) for k in ['data','exclude','random']})
assert x.shape==(1024,3) and x.notna().all().all()
x['ex-rand']=x.exclude-x.random
for g,b in x.groupby(level=0):
 print(g,b.mean(),1.96*b.sem())
