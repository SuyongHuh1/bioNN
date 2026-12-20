import pandas as pd,numpy as np
x=pd.concat([pd.read_csv(f'aux{i}.csv') for i in range(8)],ignore_index=True)
assert len(x)==1280 and not x.duplicated(['seed','type','rev','reader','mode']).any()
def pc(v):return v.map(int.bit_count)*25
for c in ['A','AB','B']:
 v=x[c+'0'].where(x.reader==0,x[c+'2'])
 x[c]=pc(v)
 if c!='A':x[c+'pos']=pc(v^(9-3*(x.rev if c=='AB' else x.seed%2)))
x['J']=(x.AB+x.B)/2;x['positive']=(x.ABpos+x.Bpos)/2
print(x.groupby(['reader','mode'])[['A','AB','B','J','positive','edB']].mean().round(3))
for c in ['J','AB','B','positive']:
 b=x.groupby(['seed','reader','mode'])[c].mean().unstack(['reader','mode'])
 for i,j in [((3,0),(2,0)),((3,1),(2,1)),((3,1),(0,0))]:
  d=b[i]-b[j];h=1.96*d.sem();print(c,i,j,np.round([d.mean(),d.mean()-h,d.mean()+h],3))
