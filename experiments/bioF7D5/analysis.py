import csv,statistics as st,math,glob,functools,operator
arms='big8 big16 dup8 dup16 div8 div16'.split()
bc=int.bit_count
R,G,skip={},{},set()
for f in sorted(glob.glob('raw/*.csv')):
 for row in csv.reader(open(f)):
  tag,s,*r=row
  s=int(s)
  if tag=='SKIP':skip.add(s);continue
  if tag=='G':
   v,m,i,o,y,*solos=r
   key=s,int(v),m
   assert key not in G and len(solos)>=2
   o=int(o)
   def indicators(z):
    loss=bool((o&15)&~z)
    gain=bc(z>>4)>bc(o>>4)
    return loss,gain,gain and not loss
   single=[indicators(int(h.split(':')[1])) for h in solos]
   allchange=indicators(int(y))
   G[key]=[int(i),o,int(y),len(solos),*allchange,*[event and not any(col) for event,col in zip(allchange,zip(*single))],all(q[2] for q in single) and not allchange[2],all(q[2] for q in single)]
   continue
  assert tag=='R'
  t,v,m=r[:3];key=s,int(v),m
  assert t=='0' and key not in R
  start,A,B,a,b,x,y,slow,aa,ab,ba,bb,c0,*scores=map(int,r[3:-1])
  p=[int(h,16) for h in r[-1]]
  assert len(p)==128 and p[-1]==a and len(scores)==4
  if key in G:
   i,o,z=G[key][:3]
   assert o%16==(p[i-1] if i else A) and z%16==p[i]
  new=A&~start
  cont=bc(functools.reduce(operator.and_,p,new))
  nb=bc(b&~B)
  R[key]=dict(J=12.5*(bc(a)+bc(b)),C=12.5*(cont+nb),A=25*bc(A),Af=25*bc(a),Bf=25*bc(b),newA=25*bc(new),continuous=25*cont,endNew=25*bc(new&a),newB=25*nb,netB=25*(bc(b)-bc(B)),const0=100*c0,constA=100*int(len({j>0 for j in scores})==1),writesA=x,writesB=y,perfect=int(a==b==15))
seeds=sorted(set(range(84000,84256))-skip)
assert set(R)=={(s,v,m) for s in seeds for v in (0,1) for m in arms} and G.keys()<=R.keys()
print('seeds',len(seeds),'skipped',sorted(skip),'runs',len(R))
metrics=list(next(iter(R.values())))
def avg(s,m,k):return (R[s,0,m][k]+R[s,1,m][k])/2
print('arm',*metrics)
for m in arms:
 print(m,*[round(st.mean(avg(s,m,k) for s in seeds),4) if k!='perfect' else sum(r[k] for key,r in R.items() if key[2]==m) for k in metrics])
with open('paired.csv','w') as f:
 w=csv.writer(f);w.writerow(['x','y','metric','delta','low','high','nonzero'])
 for x,y in [('div16','big16'),('div8','big8'),('div16','dup16'),('big16','big8')]:
  for k in metrics:
   d=[avg(s,x,k)-avg(s,y,k) for s in seeds]
   u=st.mean(d);h=3.2*st.stdev(d)/math.sqrt(len(d))
   w.writerow([x,y,k,u,u-h,u+h,sum(q!=0 for q in d)])
   if k in ('J','C','continuous','newB','Af','constA'):print(x,y,k,*[round(a,3) for a in (u,u-h,u+h)])
print('arm events missing mean_size L G U onlyL onlyG onlyU lostU allSoloU')
for m in arms:
 g=[r[3:] for key,r in G.items() if key[2]==m]
 print(m,len(g),2*len(seeds)-len(g),round(st.mean(t[0] for t in g),3),*[sum(t) for t in list(zip(*g))[1:]])
