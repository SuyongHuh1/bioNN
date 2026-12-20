import pandas as pd,numpy as np
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
def ci(x,k=1.96):
 v=x.groupby(level='seed').mean().dropna()
 h=k*v.sem();return np.round([v.mean(),v.mean()-h,v.mean()+h],3)
def pc(x):return x.map(int.bit_count)*25
key=['seed','type','rev']
x=read('main').set_index(key)
d=read('dist').set_index(key+['dist'])
p=read('cue').set_index(key+['pct','ctrl'])
for a,m in [(x,384),(d,1536),(p,3072)]:
 assert len(a)==m and a.index.is_unique and a.index.get_level_values('seed').nunique()==96
assert x.Bonly.groupby(level=['seed','type']).sum().eq(15).all()
assert x['init'].groupby(level=['seed','type']).sum().eq(15).all()
assert ((x.coreLeft<=x.core)&(x.core<=x.n)&(x.untouched<=x.remain)&(x.remain<=x.n)).all()
print('structure total',x[['n','remain','untouched','bychance','core','coreLeft','otherLeft']].sum().to_dict())
print('no edits',sum(x.n==0))
def ratio(t,num,den):
 s=t.groupby(level='seed').sum()
 print(num,den,ci(100*s[num]/s[den]))
def excess(t,num,ctrl,den):
 s=t.groupby(level='seed').sum()
 print('primary',num,ci(100*(s[num]-s[ctrl])/s[den],2.60))
x['otherN']=x.n-x.core
for j,k in [('remain','n'),('untouched','n'),('bychance','n'),('coreLeft','core'),('otherLeft','otherN')]:ratio(x,j,k)
excess(x,'remain','bychance','n')
print('active bits',d.sum().to_dict())
for i in [0,1,2,3,4]:
 t=d.xs(i,level='dist') if i else d
 print('distance',i);ratio(t,'match','bits');ratio(t,'ctrl','bits');excess(t,'match','ctrl','bits')
for k in ['init','A','AB','Bonly','Bscore','Bctrl','reset','finAgain','finCtrl']:
 print(k,ci(pc(x[k])))
print('ab minus reset',ci(pc(x.AB)-pc(x.reset)))
print('first again control',x[['errFirst','errAgain','errCtrl','editFirst','editAgain','editCtrl']].mean().round(2).to_dict())
print('primary saving',ci(x.errCtrl-x.errAgain,2.60),'vs first',ci(x.errFirst-x.errAgain))
print('paired final',ci(pc(x.finAgain)-pc(x.finCtrl)))
for i in [5,10,20,40]:
 print('pct',i)
 a,b=[p.xs((i,j),level=['pct','ctrl']).reindex(x.index) for j in [0,1]]
 for k in a.columns:
  v=pc(a[k])-pc(x.AB);w=pc(b[k])-pc(x.Bonly)
  print(k,'AB',round(pc(a[k]).mean(),3),'B',round(pc(b[k]).mean(),3),'delta AB',ci(v),'difference',ci(v-w,2.6 if i==20 and k=='same' else 1.96))
print('perfect A',sum(x.A==15),'still',sum((x.A==15)&(x.AB==15)))
good=x.A.eq(15)
print('post hoc perfect subset, descriptive only, unique seeds',x[good].index.get_level_values('seed').nunique())
for k in ['init','AB','Bonly','finAgain','finCtrl']:print(k,pc(x[k][good]).mean())
for k in ['errAgain','errCtrl']:print(k,x[k][good].mean())
for i in [20,40]:
 print(i,[pc(p.xs((i,j),level=['pct','ctrl']).reindex(x.index).same[good]).mean() for j in [0,1]])
print('subset pooled same,ctrl',x[good][['remain','bychance']].sum()/x[good].n.sum())
ds=d.groupby(level=key).sum().reindex(x.index)
print(ds[good][['match','ctrl']].sum()/ds[good].bits.sum())
print('contributing seeds',x.n.groupby(level='seed').sum().gt(0).sum(),ds.bits.groupby(level='seed').sum().gt(0).sum())
print('no pattern change A',sum(ds.bits==0),'above initial',sum(pc(x.A)>pc(x['init'])))
