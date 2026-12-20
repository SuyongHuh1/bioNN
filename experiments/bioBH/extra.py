import pandas as pd, glob
bs=[]
for f in sorted(glob.glob('*.ext')):
 a=pd.read_csv(f)
 assert len(a)==2016*96*2 and not a.duplicated(['id','rep','budget']).any()
 a['keep']/=3
 bs.append(a.groupby(['mode','budget','id']).mean().drop(columns='rep').reset_index())
b=pd.concat(bs)
b.to_csv('extra_task.csv',index=False)
print(b.groupby(['budget','mode'])[['fix','keep','perfect','intact','tries','writes']].mean().round(5))
