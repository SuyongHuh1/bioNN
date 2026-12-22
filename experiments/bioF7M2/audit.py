import csv,glob,collections,math
rows=collections.defaultdict(dict)
for file in glob.glob('raw/*.csv'):
 for r in csv.reader(open(file)):
  if r[0]=='SKIP':continue
  if r[0]=='B' and r[5] in ('0','4096'):rows[tuple(r[1:4])][r[4]+r[5]]=list(map(int,r[6:]))
  if r[0]=='W':rows[tuple(r[1:4])]['W'+r[4]]=list(map(int,r[5:]))
stats=collections.defaultdict(lambda:collections.defaultdict(list))
for (s,t,v),x in rows.items():
 if x['I0'][1]==15:continue
 p=x['WP'];q=x['WQ']
 assert p[0]==q[0]==min(x['P4096'][2],x['Q4096'][2])
 for i,tag in [(1,'A'),(2,'B')]:
  stats['H1-'+tag][s].append(25*(bin(p[i]).count('1')-bin(q[i]).count('1')))
 def success(g):
  a,b,w,f,c,n=x[g+'4096']
  return int(a+b==30 and not f)
 stats['H2'][s].append(100*(success('P')-success('Q')))
lines=open('summary.txt').readlines()
for label,z in stats.items():
 y=[sum(v)/len(v) for v in z.values()]
 n=len(y);m=sum(y)/n;e=3.5*math.sqrt(sum((v-m)**2 for v in y)/(n-1)/n)
 r=next(l.split() for l in lines if l.startswith(label+' '))
 assert int(r[1])==n and int(r[2])==sum(v!=0 for v in y)
 assert all(abs(float(u)-v)<.0000051 for u,v in zip(r[3:6],(m,m-e,m+e)))
 print(label,n,m,e)
