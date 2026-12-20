import numpy as np,pandas as pd
def read(s):return pd.concat([pd.read_csv(f'{s}{i}.csv') for i in range(8)],ignore_index=True)
key=['seed','type','rev']
def ci(x,k=1.96):
 v=x.groupby(level='seed').mean().dropna()
 h=k*v.sem();return len(v),np.round([v.mean(),v.mean()-h,v.mean()+h],3)
def pc(x):return x.map(int.bit_count)*25
x=read('main').set_index(key)
p=read('rows')
d=read('pairs')
assert x.index.is_unique and len(x)==512 and len(p)==2048 and not p.duplicated(key+['row']).any()
assert (x.undo==x.A).all() and (x.core<=x.lost).all() and (x.Bonly.groupby(level=['seed','type']).sum()==15).all()
for k in ['init','A','AB','Bonly','Bscore','Bctrl','repaired','allLost','undo','postB','readAB','readB','deltaAB','deltaB','readA']:x[k]=pc(x[k])
assert (p.groupby(key).original.mean()*100==x.A.sort_index()).all()
assert (p.groupby(key).retained.mean()*100==x.AB.sort_index()).all()
y=x[x.core>0]
print('all, eligible',len(x),len(y))
print(pd.DataFrame({'all':x.mean(),'eligible':y.mean(),'eligible_seed_mean':y.groupby(level='seed').mean().mean()}).round(3))
print('A primary',ci(y.repaired-y.random,2.60))
for i,j in [('repaired','AB'),('allLost','AB'),('postB','Bscore'),('random','AB')]:print(i,j,ci(y[i]-y[j]))
print('B primary',ci(x.readAB-x.readB,2.60))
print('delta',ci(x.deltaAB-x.deltaB))
print('perfect',len(x[x.A==100]),x[x.A==100].mean().round(2))
q=p[p.original==1]
q=q[q.retained==1].merge(q[q.retained==0],on=key)
for m in ['unit','sync','lag']:
 q[m]=100*(q[m+'_x']>q[m+'_y'])+50*(q[m+'_x']==q[m+'_y'])
g=q.groupby(key)[['unit','sync','lag']].mean()
print('C circuits',len(g))
for m in g:print(m,ci(g[m]))
print('C primary',ci(g.lag-g.unit,2.60))
print('D pairs',len(d))
for m in ['base','one','two','both']:d[m]=pc(d[m])
d['joint']=d.both-d.one-d.two+d.base
d['up']=d.joint>0;d['down']=d.joint<0
h=d.groupby(key).mean()
print(len(h),h.groupby(level='seed').mean().mean())
print('D primary',ci(h.joint,2.6))
print(d.joint.value_counts())
print('D double vs baseline',ci(h.both-h.base))
print('D both singles neutral',((d.base==d.one)&(d.base==d.two)&(d.both>d.base)).sum(),((d.base==d.one)&(d.base==d.two)&(d.both<d.base)).sum())
e=read('extra').set_index(key)
assert len(e)==512 and e.index.is_unique
for k,col in [('orig','readAB'),('old','deltaAB'),('normal','AB'),('bscore','Bscore')]:
 assert (pc(e[k]).sort_index()==x[col].sort_index()).all()
assert (e.normalInv+e.normal.groupby(level=['seed','type']).transform('sum')-e.normal==15).all()
for l,r in [('orig','invert'),('old','oldInv'),('normal','normalInv')]:
 print('exploratory',l,pc(e[l]).mean(),pc(e[r]).mean(),ci(pc(e[l])-pc(e[r])))
print('A vs B only normal',ci(x.AB-x.Bonly))
