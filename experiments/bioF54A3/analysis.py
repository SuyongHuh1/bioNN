import pandas as pd
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
key=['seed','type','rev','mode']
a=pd.read_csv('expected.csv')
pd.testing.assert_frame_equal(a.sort_values(key).reset_index(drop=True),read('ref')[a.columns].sort_values(key).reset_index(drop=True))
print('confirmed',len(a))
x=read('main')
assert len(x)==4096 and not x.duplicated(key).any() and x.groupby(key[:-1]).init.nunique().max()==1
y=x[x['mode']>0]
assert (y.zero+y['fill']==y.blank+y.miss).all() and (y.multi+y.cap==y.many).all()
assert x.query('mode==0 or mode==4').eval('edits==errors').all()
x['acc']=x.final.map(int.bit_count)*25
x['all4']=100*(x.final==15)
x['noise']*=6.25
t=x.groupby('mode')[['acc','all4','noise','edits','errors','zero','multi','blank','miss','many','fill','cap']].mean()
print(t.round(3).to_string());t.to_csv('summary.csv')
print(x.groupby(['mode','type']).acc.mean().unstack())
b=x.groupby(['seed','mode']).acc.mean().unstack()
def ci(v,k):
 h=k*v.sem();print(*(round(float(u),3) for u in (v.mean(),v.mean()-h,v.mean()+h)))
for i,j in [(3,1),(2,1),(4,3),(4,2)]:
 print(i,j);ci(b[i]-b[j],2.64)
print('interaction');ci(b[4]-b[3]-b[2]+b[1],2.64)
for i,j in [(0,1),(4,0),(5,1),(6,1),(7,1),(3,7),(3,5),(3,6)]:
 print('aux',i,j);ci(b[i]-b[j],1.96)
print(x.query('mode==1')[['errors','zero','multi','blank','miss']].sum())
