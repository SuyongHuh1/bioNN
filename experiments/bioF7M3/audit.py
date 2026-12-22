import csv,glob,math,collections
z=collections.defaultdict(dict)
for f in glob.glob('raw/*.csv'):
 for r in csv.reader(open(f)):
  if r[0]=='B' and r[5] in ('0','4096'):
   z[tuple(r[1:4])][r[4],r[5]]=tuple(map(int,r[6:]))
d=collections.defaultdict(list)
def measures(x):
 a,b,w,j,c,n=x
 return {'A':25*bin(a).count('1'),'B4':100*(b==15),'continuousBoth':100*(a+b==30 and j==0)}
for key,x in z.items():
 if x['0','0'][1]==15:continue
 ref=measures(x['3','4096'])
 for g in '12':
  for name,v in measures(x[g,'4096']).items():d[g,name,key[0]].append(v-ref[name])
rows=list(csv.DictReader(open('byseed.csv')))
assert len(rows)==len(d)
for r in rows:
 a=d[r['cap'],r['metric'],r['seed']]
 assert len(a)==int(r['paths']) and abs(sum(a)/len(a)-float(r['diff']))<1e-9
for l in open('summary.txt'):
 if not l.startswith('diff'):continue
 _,g,name,n,nz,m,lo,hi,result=l.split()
 y=[sum(a)/len(a) for (p,q,s),a in d.items() if (p,q)==(g,name)]
 assert len(y)==int(n) and sum(i!=0 for i in y)==int(nz)
 mu=sum(y)/len(y);e=3.5*math.sqrt(sum((i-mu)**2 for i in y)/len(y)/(len(y)-1))
 assert max(abs(float(i)-j) for i,j in zip((m,lo,hi),(mu,mu-e,mu+e)))<0.0000051
print('OK',len(z),len(d))
