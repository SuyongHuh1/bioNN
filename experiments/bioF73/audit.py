import csv,glob,math
from collections import defaultdict
D=defaultdict(dict)
for p in sorted(glob.glob('raw/*.csv')):
 for row in csv.reader(open(p)):
  seed,t,rev,arm=row[:4]
  a,b,f,g,u,v=map(int,row[4:10])
  count=lambda x:bin(x).count('1')
  final=int(count(a)>2 and a==u and count(v)>count(b) and int(row[18])>0)
  strong=final*int(all(int(c,16)==a for c in row[-1]))
  if arm=='X':assert (a,b)==(u,v) and int(row[17])==0
  if arm=='I':assert (f,g)==(u,v)
  D[seed,t,rev][arm]=[(count(u)+count(v))*12.5,strong*100,final*100,row[4:]]
assert len(D)==1024
for arm in 'IKCX':
 print(arm,'strong, final',*[sum(d[arm][i] for d in D.values())//100 for i in (1,2)])
print('K C identical records except opportunities',sum(d['K'][3][:11]+d['K'][3][13:]==d['C'][3][:11]+d['C'][3][13:] for d in D.values()))
rows=list(csv.DictReader(open('tests.csv')))
assert len(rows)==9
for r in rows:
 i=['J','strong','final'].index(r['metric'])
 v=defaultdict(float)
 for key,d in D.items():v[key[0]]+=(d['K'][i]-d[r['control']][i])/4
 assert len(v)==256
 m=sum(v.values())/256
 e=3*math.sqrt((sum(x*x for x in v.values())-256*m*m)/(255*256))
 for c,y in zip(('diff_pp','low','high'),(m,m-e,m+e)):assert abs(y-float(r[c]))<1e-8
print('9 paired comparisons matched')
