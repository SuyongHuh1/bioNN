import pandas as pd,numpy as np
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
key=['seed','type','rev','reader','mode']
e=pd.read_csv('expected.csv')
pd.testing.assert_frame_equal(e.sort_values(key).reset_index(drop=True),read('check')[e.columns].sort_values(key).reset_index(drop=True))
print('confirmed',len(e))
def ci(v,k=1.96):
 h=k*v.sem();return np.round([v.mean(),v.mean()-h,v.mean()+h],4)
def pc(x):return x.map(int.bit_count)*25
x=read('main')
assert len(x)==3072 and not x.duplicated(key).any() and not x.isna().any().any()
assert x.groupby(key[:-1]).A0.nunique().max()==1
for c in ['A','AB','B']:
 x[c]=np.select([x.reader==0,x.reader==1],[x[c+'0'],x[c+'1']],default=x[c+'2'])
 if c!='A':
  tag=x.rev if c=='AB' else x.seed%2
  x['pos'+c]=pc(x[c]^(9-3*tag))
 x[c]=pc(x[c])
x['J']=(x.AB+x.B)/2
x['gap']=x.A-x.AB
x['perfect']=100*(x.J==100)
x['overlap']*=12.5;x['split']*=12.5;x['ties']*=100/24
for j in ['0','1','2']:x['test'+j]=(pc(x['AB'+j])+pc(x['B'+j]))/2
t=x.groupby(['reader','mode'])[['A','AB','B','J','gap','edB','perfect','overlap','split','ties','posAB','posB','test0','test1','test2']].mean()
print(t.round(3).to_string());t.to_csv('summary.csv')
for col in ['J','AB','B','edB']:
 b=x.groupby(['seed','reader','mode'])[col].mean().unstack(['reader','mode'])
 print(col)
 for name,v in [('joint-base',b[2,1]-b[0,0]),('split-overlap',b[2].mean(axis=1)-b[1].mean(axis=1)),('split-sum',b[2].mean(axis=1)-b[0].mean(axis=1)),('interaction',b[2,1]-b[2,0]-b[0,1]+b[0,0]),('protection',b[2,1]-b[2,0])]:
  print(name,ci(v,2.60 if col=='J' and name!='protection' else 1.96))
print(x.groupby(['type','reader','mode']).J.mean().unstack())
