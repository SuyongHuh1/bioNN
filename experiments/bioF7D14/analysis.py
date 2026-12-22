from verify import verify
import csv,statistics as st,collections
data=verify()
def measure(row,target):
 w,s,p,d,n=row
 m=abs(s-1);a=(1 if s>0 else -1)*(s-p)
 same=(s>0)==(p>0);ok=(s>0)==target
 assert same==(m>a)
 return dict(M=m,D=a,N=n,C=2*n-abs(p-s),absDelta=abs(p-s),keep=100*same,accuracy=100*ok,both=100*(ok and same),wrong=100*(not ok and same),last=d[-1],recover=100*(sum(d[-3:])==0))
def band(d):
 m=st.mean(d);e=3.5*st.stdev(d)/8;nz=sum(x!=0 for x in d)
 return [round(x,6) for x in (m,m-e,m+e)]+[nz,'desc' if nz<10 else '+' if m>e else '-' if m< -e else '?']
groups=collections.defaultdict(list)
for (s,v,h,t,u,a,i),row in data.items():
 if t!=128:continue
 target=v^(a//2)^(a%2)
 x,y,z=[measure(q,target) for q in (data[s,v,-1,0,u,a,i],row,data[s,v,h,129,u,a,i])]
 m=100*(y['M']>x['D']);d=100*(x['M']>y['D'])
 gain=y['keep']-x['keep']
 values={(label+'_'+k):b for label,r in zip('IXR',[x,y,z]) for k,b in r.items()}
 values.update(Mfirst=m,Dfirst=d,H1=(gain+m-d)/2,H2=(gain+d-m)/2,H3=x['N']-y['N'],H4=y['C']-x['C'],H5=y['keep']-z['keep'])
 assert values['H1']+values['H2']==gain
 groups[h==u,s].append(values)
with open('byseed.csv','x') as f:
 out=csv.writer(f);out.writerow(['trained','seed',*values])
 for trained in (True,False):
  print('trained',trained)
  seeds=[]
  for s in range(89000,89064):
   g=groups[trained,s];assert len(g)==128
   seeds.append({k:st.mean(r[k] for r in g) for k in values})
   out.writerow([int(trained),s,*seeds[-1].values()])
  for k in ('Mfirst','Dfirst','H1','H2','H3','H4','H5'):
   print(k,*band([r[k] for r in seeds]))
  print('metric initial actual shuffled actual-shuffled interval nz verdict')
  for k in x:
   ini,actual,rnd=[[r[label+'_'+k] for r in seeds] for label in 'IXR']
   print(k,*[round(st.mean(l),5) for l in (ini,actual,rnd)],*band([b-c for b,c in zip(actual,rnd)]))
