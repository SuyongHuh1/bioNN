from report import *
x=pd.concat([pd.read_csv(f'mix{i}.csv') for i in range(8)],ignore_index=True)
assert len(x)==512*4*6*2
x=x.query('free==1').copy()
x['trial']=x.groupby(['seed','condition']).cumcount()
a=x.pivot(index=['seed','trial'],columns='condition',values='internal')
r=[]
for j in ['16','4','1']:
 u,v=a['a'+j],a['b'+j]
 b=pd.DataFrame({'A':u,'B':v,'mean':(u+v)/2,'both':((u>0)&(v>0)).astype(float),'joint':(.5+.5*np.sign(u))*(.5+.5*np.sign(v))}).groupby('seed').mean()
 r.append(b)
 print(j,b.mean().to_dict())
 if j!='16':
  for k in b.columns:print(k,ci(b[k]-r[0][k]))
print(x.groupby('condition').mean(numeric_only=True))
