import csv,glob,collections,statistics as st
D={}
for file in sorted(glob.glob('raw/*.csv')):
 for tag,s,t,r,arm,n,*v in csv.reader(open(file)):
  key=int(s),t,r
  D.setdefault(key,{})[tag+arm+n]=list(map(int,v))
assert len(D)==128
def score(x):return 25*sum(bool(x&(1<<i)) for i in range(4))
pairs=collections.defaultdict(lambda:collections.defaultdict(list))
for (s,t,r),x in D.items():
 a,b=[x['AI'+n][0] for n in ['128','4096']]
 pairs['H1 pct'][s].append(score(b)-score(a))
 pairs['H1 all'][s].append(100*((b==15)-(a==15)))
 for g in 'IR':
  prev=0;done=False
  for n in [128,1024,4096]:
   m,w,h=x['A'+g+str(n)]
   assert w>=prev and h%4==0 and (not done or (m==15 and w==prev))
   prev=w;done=m==15
 if b!=15:assert len(x)==6;continue
 for g in 'IP':
  prev=0;done=False
  for n in [0,128,1024,4096]:
   f,m,w,j,c,h=x['B'+g+str(n)]
   assert w>=prev and h%4==0 and (not done or (m==15 and w==prev and f==old))
   prev=w;done=m==15;old=f
 init=x['BI0'][1]
 if init==15:continue
 f,m=x['BI4096'][:2];p,q=x['BP4096'][:2]
 for label,y in [('H2 lost',100*(f!=15)),('H2 gain',score(m)-score(init)),('H3 A',score(p)-score(f)),('H3 B',score(q)-score(m))]:pairs[label][s].append(y)
lines=open('summary.txt').readlines()
for key,z in pairs.items():
 a=[sum(g)/len(g) for g in z.values()]
 mu=sum(a)/len(a);e=3.5*(sum((b-mu)**2 for b in a)/len(a)/(len(a)-1))**.5
 row=next(l for l in lines if l.startswith(key+' ')).split()
 assert len(a)==int(row[2]) and max(abs(x-float(y)) for x,y in zip([mu,mu-e,mu+e],row[4:7]))<.0000051
print('OK',len(D),len(pairs))
