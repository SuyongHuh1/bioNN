import pandas as pd,numpy as np
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
def ci(v,k=1.96):
 h=k*v.sem();return np.round([v.mean(),v.mean()-h,v.mean()+h],3)
if __name__=='__main__':
 x=read('main')
 assert len(x)==3584 and not x.duplicated(['seed','type','rev','mode']).any()
 assert x.groupby(['seed','type','rev']).initial.nunique().max()==1 and (x.errors>=x.zero+x.multi).all()
 assert x.groupby(['seed','type','mode']).initial.sum().eq(15).all()
 x['kept']=(x.A & x.afterA).map(int.bit_count)*25
 x['lost']=(x.A & ~x.afterA).map(int.bit_count)*25
 x['perfect']=100*(x.A==15)
 for k in ['initial','A','B0','afterA','afterB']:x[k]=x[k].map(int.bit_count)*25
 x['forget']=x.A-x.afterA;x['learn']=x.afterB-x.B0;x['joint']=(x.afterA+x.afterB)/2
 t=x.groupby('mode').mean()
 t['none']=100*t.zero/t.errors;t['retention']=100*t.kept/t.A
 print(t[['factor','initial','A','perfect','edits','none','B0','afterA','afterB','forget','learn','retention','joint','editB']].round(3).to_string())
 t.to_csv('summary.csv')
 b=x.groupby(['seed','mode']).mean()
 for i,j in [(1,0),(2,0),(3,0),(1,4),(2,5),(3,6),(3,1),(3,2)]:
  d=b.xs(i,level=1)-b.xs(j,level=1)
  print(i,j, 'A',ci(d.A,2.82),'joint',ci(d.joint),'forget',ci(d.forget),'learn',ci(d.learn))
 for i in range(7):print('mode',i,'forget',ci(b.xs(i,level=1).forget),'learn',ci(b.xs(i,level=1).learn))
 print(x.groupby(['mode','type']).A.mean().unstack())
 y=read('main')
 y['both']=(y.afterA==15)&(y.afterB==15)
 print('perfect A subset N, still perfect, all eight correct')
 print(pd.concat([y.query('A==15').groupby('mode').size(),y.query('A==15 and afterA==15').groupby('mode').size(),y.groupby('mode').both.sum()],axis=1).fillna(0))
