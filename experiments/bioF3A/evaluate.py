from report import *
x=pd.concat([pd.read_csv(f'extra{i}.csv') for i in range(8)])
assert len(x)==512*2*2*14
a=x.groupby(['free','condition','seed']).mean().reset_index()
m=a.groupby(['free','condition']).mean()
print(m.round(5));m.to_csv('extraMeans.csv')
for metric in ['internal','partner','sign']:
 v=a[a.free==1].pivot(index='seed',columns='condition',values=metric)
 print(metric)
 for j in ['r1','r4','A','after','new','B']:
  print(j,ci(v[j]))
 for i,j in [('A','shuffle'),('A','alternating'),('A','cutDirect'),('matched','cutDirect'),('A','cutAllIn'),('after','quiet'),('new','B'),('A','r1')]:
  print(i,j,ci(v[i]-v[j]))
print('release effect',ci(a.query("free==1 and condition=='A'").internal.values-a.query("free==0 and condition=='A'").internal.values))
print('live');print(data().query("sc==0 and condition=='live'").groupby(['mode','rep'])[['delta','align','alive']].mean())
