import pandas as pd
x=pd.read_csv('derived.csv')
for m,y in x.groupby('model',sort=False):
 print(m,'A changed pooled remaining %, lost A correct %, B without writes, median B writes, initial constant predictions',round(100*y.remain.sum()/y.altered.sum(),2),round(100*y.loss.sum()/y.A.sum(),2),y.wB.eq(0).sum(),y.wB.median(),y.pred.isin([0,255]).sum())
for t,y in x.groupby('type'):
 b=y.groupby(['seed','arm']).drift.mean().unstack()
 v=b[5]-b[6]
 print('G4-G5 drift',t,v.mean(),v.mean()-2.8*v.sem(),v.mean()+2.8*v.sem())
for m in ['G0','G4','G5']:
 y=x[x.model==m].drop_duplicates(['seed','type'])
 print(m,'initial all zero, all one, only one output count vector, nonzero mix with constant prediction, total',sum(y.pred==0),sum(y.pred==255),sum(y.states==1),sum((y['mix']>0)&y.pred.isin([0,255])),len(y))
for m in ['G0','G4','G5']:
 rows=pd.concat([pd.read_csv(f,header=None) for f in __import__('glob').glob('confirm/*.csv')])
 rows=rows[rows[3]=={'G0':0,'G4':5,'G5':6}[m]]
 def constant(mask):return mask.isin([0,15])
 a=rows[12]^(9-3*rows[2]);ab=rows[13]^(9-3*rows[2]);b=rows[14]^(9-3*(rows[0]%2))
 print(m,'A constant before, A constant after A, A constant after B, B constant after B, AB+B constant after B, total',constant(rows[10]%16).sum(),constant(a).sum(),constant(ab).sum(),constant(b).sum(),(ab+16*b).isin([0,255]).sum(),len(rows))
