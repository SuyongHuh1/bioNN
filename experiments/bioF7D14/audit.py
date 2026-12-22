import csv,glob,collections,statistics as st
d={};counts=collections.defaultdict(list)
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  if r[0]=='K':continue
  if r[0]=='H':
   seed,v,h,t,u,a,w,s=map(int,r[1:])
   continue
  i,n,p=map(int,r[:3])
  # 출력이 바뀌기까지 필요한 최소 2점 단위 수와 반대 방향 순변화
  margin=s//2 if s>0 else 1-s//2
  loss=(s-p)//2 if s>0 else (p-s)//2
  keep=int((s>0)==(p>0))
  assert keep==(loss<margin)
  d[seed,v,h,t,u,a,i]=(margin,loss,keep,n,2*(n-abs(loss)))
for (seed,v,h,t,u,a,i),(m,l,k,n,c) in d.items():
 if t!=128:continue
 b,r,e,j,z=d[seed,v,-1,0,u,a,i]
 other=d[seed,v,h,129,u,a,i][2]
 x=(m>r);y=(b>l)
 counts[int(h==u),seed].append([50*((x-e)+(k-y)),50*((y-e)+(k-x)),j-n,c-z,100*(k-other)])
for row in csv.DictReader(open('byseed.csv')):
 key=int(row['trained']),int(row['seed'])
 for i,x in enumerate(zip(*counts[key]),1):assert st.mean(x)==float(row['H'+str(i)])
for line in open('summary.txt'):
 if line.startswith('trained'):tr=int('True' in line)
 elif line.startswith('H'):
  name,m,lo,hi,*_=line.split()
  vals=[st.mean(r[int(name[1])-1] for r in counts[tr,s]) for s in range(89000,89064)]
  mean=st.mean(vals);half=3.5*st.stdev(vals)/8
  assert max(abs(float(x)-y) for x,y in zip((m,lo,hi),(mean,mean-half,mean+half)))<0.00000051
print('OK',len(d),len(counts))
