exec(open('report.py').read().split("r=read('r'")[0])
r=read('f',[1,4,8,12,20]);t=read('x',[8,12,20])
assert (t.groupby(['d','seed','t']).size()==72).all()
t=t[t.step==32].copy()
t['acc']=1-(t.need-t.fix+t.hurt)/128
t['base']=1-t.need/128
t['checks']=32+t.extra
t['complete']=(t.acc==1).astype(float)
g=t.groupby(['check','mode'])
a=g[['base','acc','proposals','edits','complete','exact','checks']].mean()
a['corrected']=g.fix.sum()/g.need.sum();a['kept']=1-g.hurt.sum()/(128*g.size()-g.need.sum())
a.to_csv('more.csv');print(len(t)//24,a.round(4).to_string())
print(r[r.minhop>=4].groupby('mode').fix.mean())
exec('def ci'+open('report.py').read().split('def ci')[1].split('for h in')[0])
ci(t[t.check==9],'acc')
ci(r[r.minhop>=4],'fix')
ci(t[t.check==9],'complete')
print('per on and depth')
print(t[t.check==9].groupby(['d','on','mode']).acc.mean().unstack().round(4))
print('combo - base and local, net error reduction')
z=t[t.check==9].pivot(index=['d','seed','t'],columns='mode',values='acc')
z['base']=t[t.check==9].groupby(['d','seed','t']).base.mean()
rng=np.random.default_rng(90)
for n in ['base','local']:
 a=z.combo-z[n];print(n,(a>0).sum(),(a<0).sum(),a.mean())
 idx=pd.MultiIndex.from_product([[8,12,20],range(4500,4580)])
 q=a.groupby(['d','seed']).agg(['sum','count']).reindex(idx,fill_value=0)
 ix=rng.integers(0,80,(5000,3,80))+np.arange(3)[None,:,None]*80
 print(np.quantile(q['sum'].values[ix].sum((1,2))/q['count'].values[ix].sum((1,2)),[.025,.975]))
