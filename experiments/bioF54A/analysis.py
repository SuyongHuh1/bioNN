import pandas as pd
x=pd.concat(pd.read_csv(f'main{i}.csv') for i in range(8))
assert not x.duplicated(['seed','type','home','end','rev','mode']).any()
z=x.groupby('seed').size()
print('total',len(x),'missing',z[z!=48])
x=x[x.seed.isin(z[z==48].index)].copy()
assert x.groupby(['seed','type','rev','home','end']).init.nunique().max()==1
assert (x.query('mode==0').errors==x.query('mode==0').edits).all()
assert (x.query('mode<2').live==x.query('mode<2').final).all()
def bits(q):return q.map(lambda a:bin(a).count('1'))
x['acc']=25*bits(x.final)
x['initial']=25*bits(x.init)
assert x.groupby(['seed','type','home','end','mode']).initial.mean().eq(50).all()
x['livepct']=25*bits(x.live)
x['perfect']=100*(x.final==15)
x['gain']=bits(x.final&~x.init)
x['loss']=bits(x.init&~x.final)
x['noise']*=6.25
k=['mode','home','end']
r=x.groupby(k)[['acc','livepct','perfect','noise','edits','errors','zero','multi','gain','loss','changed']].mean()
for t in ['zero','multi','edits']:r[t+'Rate']=r[t]/r.errors
print(r.round(4).to_string())
r.to_csv('summary.csv')
print(x.groupby(k+['type']).acc.mean().unstack())
b=x.groupby(['seed']+k).acc.mean().unstack(k)
def f(m,h,t):return b[m,h,t]
l=f(1,1,22);d=f(0,1,22)
def show(name,v):print(name,round(v.mean(),4),round(v.mean()-2.64*v.sem(),4),round(v.mean()+2.64*v.sem(),4))
show('L-D',l-d);show('L-chance',l-50);show('LE-L',f(2,1,22)-l)
show('interaction',l-f(1,0,22)-f(1,1,14)+f(1,0,14))
show('L-homeOnly',l-f(1,1,14))
show('L-lateOnly',l-f(1,0,22))
print(x.query("home==1 and end==22").groupby('mode')[['edits','errors','gain','loss','zero','multi']].sum())
print(x.query("home==1 and end==22").groupby('mode').acc.value_counts())
