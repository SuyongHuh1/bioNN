import pandas as pd,numpy as np
def read(s):return pd.concat([pd.read_csv(s+str(i)+'.csv') for i in range(8)])
x=read('pairs');r=read('roles')
assert len(x)==128*10*2*16 and len(r)==128*10*2*8
k=['graph','delay','scatter','gap']
y=r.groupby(k)[['base','positive','negative','usable']].mean()
y.to_csv('activity.csv')
print(y.round(2))
def show(x,name):
 rows=[]
 for j,a in x.groupby(k+['kind']):
  b=a[a.eligible==1]
  z=a.groupby('seed').split.mean().values
  ci=np.quantile(np.random.default_rng(612).choice(z,(4000,len(z))).mean(1),[.025,.975])
  q=b.groupby('seed').strict.max()
  rows.append([*j,len(b),len(q),q.sum(),b.strict.mean(),b.cos.mean(),b.overlap.mean(),b.base.mean(),b.own.mean(),b.swap.mean(),b.split.mean(),z.mean(),*ci])
 a=pd.DataFrame(rows,columns=k+['kind','n','nets','strictN','strict','cos','overlap','base','own','swap','delta','all','lo','hi'])
 a.to_csv(name+'.csv',index=False);return a
a=show(x,'effects');print(a[a.kind==0].round(3).to_string(index=False));print(a[(a.kind==1)&(a.gap==64)].round(2).to_string(index=False))
p=read('lateP');q=read('abc')
assert len(q)==2560 and len(p)==40960
e=show(p,'lateEffects')
print(e.query("gap==64 and kind==0").round(3).to_string(index=False))
q['detected']=q['reverse']>0
q['farHit']=q.far>0
z=q.groupby(k)[['any','rate','repeat','detected','farHit']].mean()
z['sameFraction']=z['repeat']/z.rate
z.loc[z.index.get_level_values('scatter')==1,'farHit']=np.nan
print(z.round(4).to_string());z.to_csv('abcMeans.csv')
print(p.query("gap==64 and kind==0 and graph==2 and delay==1 and scatter==0 and eligible==1").groupby('overlap').agg(n=('a','size'),strict=('strict','sum'),effect=('split','mean')))
u=pd.concat([pd.read_csv(f'states{i}.csv',names=['seed']+k+['A','B','na','nb','dist']) for i in range(8)])
m=p[p.kind==0].copy();m['A']=m.a//2;m['B']=m.b//2
m=m.merge(u,on=['seed']+k+['A','B'],validate='m:1')
assert (m.query('dist==0').split==0).all()
full=m.query("eligible==1 and gap==64").copy()
full["status"]=np.select([full.dist==0,(full.na==0)|(full.nb==0),full.na==full.nb],["same","zero","equal"],default="positive")
strata=full.groupby(["graph","delay","scatter","status"]).agg(n=("a","size"),nets=("seed","nunique"),strict=("strict","sum"),delta=("split","mean"))
strata.to_csv("strata.csv")
print(strata.round(3))
m=m.query('eligible==1 and gap==64 and graph==2 and delay==1 and scatter==0')
for label,c in [('all',m),('different',m[m.dist>0]),('active',m.query('na>0 and nb>0')),('matched',m.query('na==nb and na>0')),('matchedDiff',m.query('na==nb and na>0 and dist>0'))]:
 print(label,len(c),c.seed.nunique(),c.strict.sum(),c.split.mean(),c.overlap.value_counts().to_dict())
