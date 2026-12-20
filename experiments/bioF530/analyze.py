import pandas as pd
x=pd.concat(pd.read_csv('data%d.csv'%i) for i in range(8))
ids=['seed','type','a']
assert len(x)==3072 and not x.duplicated(ids+['kind','end']).any()
old=pd.read_csv('prior.csv').set_index(ids)
a=x.query('end==14').pivot(index=ids,columns='kind')
assert (a.rev[0]-old.rev).abs().max()==0
assert (a.safe[0]-old.safe).min()>=0
assert (a['fix'][0]-old['fix']).min()>=0
g=pd.DataFrame({'cat':old.cat,'rev':a.rev[0]})
for i,name in enumerate(['one','up','same','cross']):
 for key in ['fix','safe','perfect','exclusive']:
  g[name+key]=a[key][i]>0
g['single']=g.onesafe|g.upsafe
g['pair']=g.samesafe|g.crosssafe
g['any']=g.single|g.pair
g['pair_only']=g.pair&~g.single
g['pair_only_fix']=g.pair&~g.onefix&~g.upfix
g['perfect']=g.oneperfect|g.upperfect|g.sameperfect|g.crossperfect
g['paired_help']=g.pair&~g.onesafe
g.to_csv('cases.csv')
for j in [g,g[g.cat==0]]:
 print(len(j));print(j.sum())
print(g.groupby('cat')[['onesafe','upsafe','single','samesafe','crosssafe','pair_only','any']].sum())
for (end,k),w in x.groupby(['end','kind']):
 print(end,k,'fix safe perfect',*(int((w[c]>0).sum()) for c in ['fix','safe','perfect']),'random prob', (w.safe/w.total).mean(),'total',w.total.sum()/4)
p=(a.safe[2]+a.safe[3])/(a.total[2]+a.total[3])
print('uniform all pair',p.mean(),p[old.cat==0].mean())
late=x.query('end==22').pivot(index=ids,columns='kind')
print('late single union',((late.safe>0).any(axis=1)).sum(),'changed rows',(late.rev[0]!=a.rev[0]).sum())
print('only pair')
print(g[g.pair_only].iloc[:10].to_string())
