import pandas as pd,numpy as np,glob
a=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('a[0-9]*.csv'))])
print('circuits, stalls, no swap, unique',len(a.drop_duplicates(['d','seed','f'])),sum(a.kind=='swap'),sum((a.kind=='swap')&(a.matched==0)),len(a.drop_duplicates(['d','seed'])))
def metrics(x):
 return pd.Series(dict(n=len(x),fix=x.fix.sum()/x.need.sum(),keep=1-x.damage.sum()/(128-x.need).sum(),acc=1-(x.need-x.fix+x.damage).mean()/128,perfect=x.perfect.mean(),exact=x.exact.mean(),accepted=x.accepted.mean(),drift=x.drift.mean(),patterns=x.pattern_count.mean()))
frames=[]
for q in (2,3):
 for f in sorted(glob.glob(f'f{q}_*.csv')):
  b=pd.read_csv(f);b['threshold']=q;frames.append(b)
b=pd.concat(frames,ignore_index=True)
assert b.groupby(['threshold','d','seed','task']).size().eq(7).all()
b.groupby(['threshold','d','task','mode']).apply(metrics,include_groups=False).to_csv('follow_depth.csv')
t=b.groupby(['threshold','task','mode']).apply(metrics,include_groups=False);t.to_csv('follow_results.csv')
print(t[['n','fix','keep','acc','drift']].round(4).to_string())
rng=np.random.default_rng(84)
out=[]
for (q,task),x in b.groupby(['threshold','task']):
 p=x.pivot(index=['d','seed'],columns='mode',values=['fix','damage'])
 score=(p['fix']-p['damage'])/128
 for m,r in [('swap','free'),('balanced','free'),('soft','free'),('free','crossFree'),('swap','crossSwap')]:
  diff=(score[m]-score[r]).to_numpy();lo,hi=np.quantile(rng.choice(diff,size=(5000,len(diff))).mean(1),[.025,.975])
  out.append([q,task,m,r,diff.mean(),lo,hi])
pd.DataFrame(out,columns=['threshold','task','mode','ref','delta','lo','hi']).to_csv('moreci.csv',index=False)
