import pandas as pd
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
key=['seed','type','rev','mode']
a=pd.read_csv('expected.csv')
pd.testing.assert_frame_equal(a.sort_values(key).reset_index(drop=True),read('ref')[a.columns].sort_values(key).reset_index(drop=True))
print('confirmed',len(a))
x=read('main')
assert len(x)==4096 and not x.duplicated(key).any() and x.groupby(key[:-1]).init.nunique().max()==1 and not x.isna().any().any()
assert x.query('mode<5').eval('edits==errors').all()
assert x.query('errors>0').groupby(key[:-1]).mass.apply(lambda v:v.min()>=0).all()
x['acc']=x.final.map(int.bit_count)*25
x['all4']=100*(x.final==15)
x['noise']*=6.25
t=x.groupby('mode')[['acc','all4','noise','edits','errors','zero','multi','blank','depthSum']].mean()
t['depth']=t.depthSum/t.edits
t['nonePct']=100*t.zero/t.errors
t['multiPct']=100*t.multi/t.errors
print(t.round(3).to_string());t.to_csv('summary.csv')
print(x.query('errors>0').groupby('mode')[['mass','eff']].median())
print(x.groupby(['mode','type']).acc.mean().unstack())
b=x.groupby(['seed','mode']).acc.mean().unstack()
def ci(v,k):
 h=k*v.sem();print(*(round(float(u),3) for u in (v.mean(),v.mean()-h,v.mean()+h)))
for i,j in [(3,0),(4,0),(6,5),(7,5)]:
 print(i,j);ci(b[i]-b[j],2.60)
print('interaction');ci(b[3]-b[1]-b[2]+b[0],1.96)
for i,j in [(1,0),(2,0),(3,1),(3,2),(6,3),(7,4),(6,0)]:
 print('aux',i,j);ci(b[i]-b[j],1.96)
for p,q in [(6,3),(7,4)]:
 print('explore change L minus change D',p);ci(b[p]-b[5]-b[q]+b[0],1.96)
w=x.groupby(['seed','mode','type']).acc.mean().unstack(['mode','type'])
for p,q in [(3,0),(6,5),(7,5)]:
 print('explore T0-T5 change',p);ci(w[p,0]-w[q,0]-w[p,5]+w[q,5],1.96)
