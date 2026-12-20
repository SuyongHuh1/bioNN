import pandas as pd
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
key=['seed','type','rev','mode']
a=pd.read_csv('expected.csv')
pd.testing.assert_frame_equal(a.sort_values(key).reset_index(drop=True),read('ref')[a.columns].sort_values(key).reset_index(drop=True))
print('confirmed',len(a))
x=read('main')
assert len(x)==6144 and not x.duplicated(key).any() and x.groupby(key[:-1]).init.nunique().max()==1 and not x.isna().any().any()
assert x.query('mode%6==0').eval('edits==errors').all()
assert x.query('errors>0').groupby(key[:-1]).mass.apply(lambda v:v.min()>=0).all()
x['acc']=x.final.map(int.bit_count)*25
x['all4']=100*(x.final==15)
x['noise']*=6.25
t=x.groupby('mode')[['acc','all4','noise','edits','errors','zero','multi','blank','depthSum']].mean()
t['depth']=t.depthSum/t.edits
t['nonePct']=100*t.zero/t.errors
t['multiPct']=100*t.multi/t.errors
print(t.round(3).to_string());t.to_csv('summary.csv')
b=x.groupby(['seed','mode']).acc.mean().unstack()
def ci(v,k=1.96):
 h=k*v.sem();return [round(float(u),3) for u in (v.mean(),v.mean()-h,v.mean()+h)]
for o in [0,6]:
 for i,j in [(1,0),(2,1),(3,2),(4,2),(5,2)]:
  print(i+o,j+o,ci(b[i+o]-b[j+o],2.9), 'edits ratio',round(t.edits[i+o]/t.edits[j+o],3))
w=x.groupby(['seed','mode','type']).acc.mean().unstack(['mode','type'])
print(w.mean().unstack())
for i in range(6):
 print('T0-T5 interaction S-M',i,ci(w[6+i,0]-w[i,0]-w[6+i,5]+w[i,5]))
z=read('time')
assert len(z)==x.query('mode%6==1').edits.sum()
for m,y in z.groupby('mode'):
 print('clock',m,len(y),y.scaled.mean(),y.scaled.median(),y.wait.quantile([.5,.9,.99]).values, (y.wait<1/16).mean())
print('control L S vs M',ci(b[8]-b[2]))
print('structure by policy')
for o in (0,6):
 for i in (2,3,4,5):
  print(i+o,ci(w[i+o,0]-w[1+o,0]-w[i+o,5]+w[1+o,5]))
