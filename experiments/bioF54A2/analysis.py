import pandas as pd
def read(p):
 x=pd.concat(pd.read_csv(p+str(i)+'.csv') for i in range(8))
 assert not x.duplicated(['seed','type','home','end','rev','mode']).any() and not x.isna().any().any()
 assert x.groupby(['seed','type','home','end','rev']).init.nunique().max()==1
 def bits(t):return t.map(lambda v:bin(v).count('1'))
 x['acc']=bits(x.final)*25
 x['perfect']=100*(x.final==15)
 x['gain']=bits(x.final&~x.init);x['loss']=bits(x.init&~x.final)
 x['noise']*=6.25
 assert bits(x.init).groupby([x.seed,x.type,x.home,x.end,x['mode']]).mean().eq(2).all()
 assert ((x.edits>=x.errors-x.zero+x.multi)&(x.changed<=x.edits)).all()
 return x
if __name__=='__main__':
 x=read('main')
 z=x.groupby('seed').size()
 print('raw',len(x),'incomplete',z[z!=80])
 x=x[x.seed.isin(z[z==80].index)]
 print('included',len(x))
 t=x.groupby(['mode','home','end'])[['acc','perfect','noise','errors','edits','zero','multi','changed','gain','loss']].mean()
 for k in ['edits','zero','multi']:t[k+'Rate']=t[k]/t.errors
 print(t.round(4).to_string());t.to_csv('summary.csv')
 y=x.query('home==1 and end==22')
 print(y.groupby(['mode','type'])[['acc','perfect','noise','edits','zero','multi']].mean().round(3))
 print(y.groupby('mode')[['gain','loss','edits','errors','multi','zero']].sum())
 b=x.groupby(['seed','mode','home','end']).acc.mean().unstack(['mode','home','end'])
 def ci(v,c=2.64):
  w=c*v.sem()
  return [round(j,3) for j in (v.mean(),v.mean()-w,v.mean()+w)]
 def interaction(m):return b[m,1,22]-b[m,0,22]-b[m,1,14]+b[m,0,14]
 for m in range(5):
  print('method',m,'vs L',ci(b[m,1,22]-b[1,1,22]),'vs D',ci(b[m,1,22]-b[0,1,22]),'interaction',ci(interaction(m),1.96),'vs L int',ci(interaction(m)-interaction(1),1.96))
