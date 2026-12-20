import pandas as pd
def load(prefix='run'):
 b=pd.concat(pd.read_csv(prefix+str(i)+'.csv') for i in range(8))
 assert not b.duplicated(['seed','type','end','rev','mode']).any() and not b.isna().any().any()
 assert b.groupby(['seed','type','end','rev']).init.nunique().max()==1
 for k in ['init','live','final','learnedDual','dual','needed']:
  b[k+'pct']=b[k].map(lambda n:25*bin(n).count('1'))
 assert b.groupby(['seed','type','end','mode']).initpct.mean().eq(50).all()
 b['solved']=100*(b.final==15)
 b['gain']=(b.final&~b.init).map(lambda n:bin(n).count('1'))
 b['lost']=(b.init&~b.final).map(lambda n:bin(n).count('1'))
 b['joint']=b.learnedDual>0
 return b
if __name__=='__main__':
 b=load()
 assert b.groupby('seed').size().min()>=40
 print(len(b),b.seed.nunique(),b[['seed','type']].drop_duplicates().shape)
 z=b.groupby(['end','mode'])[['livepct','finalpct','solved','gain','lost','joint','proposals','random','changed','stable']].mean()
 print(z.round(3).to_string())
 z.to_csv('summary.csv')
 print(b.groupby(['end','mode'])[['gain','lost','joint']].sum())
 print(b.groupby(['end','type','mode']).finalpct.mean().unstack().round(2))
 for end in [22,14]:
  w=b[b.end==end].groupby(['seed','mode']).finalpct.mean().unstack()
  assert len(w)==64
  for k in ['R','F','S','U','Z','I',50]:
   v=w.EF-(w[k] if k!=50 else k)
   print(end,k,round(v.mean(),4),round(v.sem()*2.7,4))
