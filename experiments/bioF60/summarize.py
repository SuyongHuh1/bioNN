import pandas as pd,numpy as np,glob,pathlib
cols='seed type rev valid A AB0 B0 edits0 AB1 B1 edits1 AD BD evaluations seconds changed'.split()
x=pd.concat([pd.read_csv(f,names=cols) for f in sorted(glob.glob('confirm/*.csv'))],ignore_index=True)
assert set(zip(x.seed,x.type,x.rev))=={(s,t,r) for s in range(22000,22032) for t in (0,5) for r in (0,1)} and len(x)==128
assert not x.isna().any().any()
for r in x.itertuples():
 p=pathlib.Path(f'confirm/{r.seed}_{r.type}_{r.rev}')
 m=[int(l.split()[0]) for l in p.with_suffix('.log').read_text().splitlines()]
 assert len(m)==r.evaluations<=4096 and max(map(int.bit_count,m))==(r.AD+16*r.BD).bit_count()
 assert len(p.with_suffix('.D').read_text().split())==r.changed
for k in ['0','1','D']:
 a,b=('AD','BD') if k=='D' else ('AB'+k,'B'+k)
 x['J'+k]=(x[a].map(int.bit_count)+x[b].map(int.bit_count))*12.5
 x['hit'+k]=x['J'+k]==100
 print(k,'A/AB/B/J/perfect',x.A.map(int.bit_count).mean()*25,x[a].map(int.bit_count).mean()*25,x[b].map(int.bit_count).mean()*25,x['J'+k].mean(),x['hit'+k].sum())
x['sat']=x.hit0|x.hit1|x.hitD
x['status']=np.where(x.sat,'SAT','UNKNOWN')
x.to_csv('conditions.csv',index=False)
idx=np.random.default_rng(600).integers(32,size=(10000,32))
def rate(label,keep):
 a=x.sat.to_numpy().reshape(32,4); b=keep.to_numpy().reshape(32,4)
 v=(a&b).sum(axis=1)[idx].sum(axis=1)/b.sum(axis=1)[idx].sum(axis=1)
 print(label,(a&b).sum(),b.sum(),np.round(np.percentile(v,[2.5,97.5])*100,2))
 return v
rate('all',x.seed>0);rate('fail0',~x.hit0);rate('fail1',~x.hit1);rate('bothfail',~x.hit1&~x.hit0)
t0=rate('T0',x.type==0);t5=rate('T5',x.type==5)
print('diff',np.percentile(t5-t0,[2.5,97.5]))
print(x.groupby(['type','status']).size(),x.groupby(['seed','type']).sat.sum().value_counts())
print(x.JD.value_counts(),x.evaluations.sum(),x.seconds.max(),x[x.hitD][['changed','evaluations']].median())
print(x[x.hit0|x.hit1|~x.sat].head(4).to_string())
print('A perfect',sum(x.A==15),'A perfect and SAT',sum((x.A==15)&x.sat))
print('saturated',sum(x.evaluations==4096))
