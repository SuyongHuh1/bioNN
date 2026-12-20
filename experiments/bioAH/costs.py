import pandas as pd
t=[]
for f in ['follow','ex2_','ex4_']:
 a=pd.concat([pd.read_csv(f+str(i)+'.csv') for i in [4,8,12,20]])
 assert (a.nonempty<=a.queries).all()
 assert (a.flips<=a.events*8).all()
 q=a.groupby(['blocks','mode'])[['queries','nonempty','events','flips']].mean().reset_index()
 q['experiment']=f
 t.append(q)
pd.concat(t).to_csv('costs.csv',index=False)
