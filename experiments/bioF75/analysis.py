import csv,math,numpy as np
from collections import defaultdict,Counter
from statistics import mean
pc=int.bit_count
groups=defaultdict(lambda:defaultdict(list))
counts=Counter()
columns='outside joint loss A unseenB J seenCorrect seenWrong'.split()
def avg(x):return np.mean(x,axis=0)
def analyze(key,T,W,D,S):
 assert len(T)==128 and len(S[-1])==128 and int(S[11])==sum(map(len,W.values()))
 counts['conditions']+=1
 for start,obs in W.items():
  assert not T[start][1]
  window=[T[j] for j in range(start+1,min(start+4,128)+1)]
  ok=sum(y<<j for j,(_,y,_) in enumerate(window))
  counts['windows']+=1
  for q,(w,a,f,stop) in obs.items():
   counts['proposals']+=1
   assert f&a==f and f<16 and a<16
   if stop:
    assert stop<4 and q in W[start+stop]
    counts['early']+=1;continue
   if len(window)<4:counts['cut']+=1;continue
   counts['complete']+=1
   if pc(a&ok)>=2:counts['repeatArrival']+=1
   if pc(f&ok)>=2:
    counts['repeatF']+=1
    labels={r for i,(r,y,u) in enumerate(window) if y and f>>i&1}
    counts['distinct' if len(labels)>1 else 'sameOnly']+=1
    counts['alsoWrong']+=int(bool(f&~ok))
    counts['nearOutput']+=int(any(y and f>>i&1 and abs(u)<=2 for i,(r,y,u) in enumerate(window)))
 for start,rule,v in D:
  k,ix=v[:2];pairs=list(zip(v[2:2+2*k:2],v[3:2+2*k:2]));base,x,y,both,l,r,z=v[-7:]
  assert len(v)==2*k+9 and k and ix<k
  window=[T[i] for i in range(start+1,start+5)]
  ok=sum(c<<i for i,(_,c,_) in enumerate(window))
  good=bad=0
  for row,c,_ in window:
   if c:good|=16<<row
   else:bad|=16<<row
  unseen=240&~(good|bad)
  for a,b in pairs:
   _,da,fa,sa=W[start][a];_,db,fb,sb=W[start][b]
   assert not sa and not sb
   if rule=='R':assert da==db and pc(fa&ok)>=2 and pc(fb&ok)==1
   if rule=='S':assert da==db and pc(fa)==pc(fb)>0 and 2*pc(fa&ok)>pc(fa)>=2*pc(fb&ok)
   if rule=='U':assert pc(fa&ok)>=2 and pc(db&ok)>=2
  def score(m):
   rate=lambda mask:pc(m&mask)/pc(mask) if mask else -1.
   return [rate(15|unseen),float((m&15)==(base&15) and pc(m>>4)>pc(base>>4)),float(pc(m&15)<pc(base&15)),rate(15),rate(unseen),rate(255),rate(good),rate(bad)]
  for mode,first,second,none in [('one',x,y,both),('group',l,r,z)]:
   if mode=='group' and k<2:continue
   if rule=='U' and mode=='one' and pairs[ix][0]==pairs[ix][1]:first=second=base
   values=np.array([score(m) for m in (first,second,base,none)]).T
   groups[rule,mode][key].append(values)
for s in range(39000,39128):
 assert not open(f'raw/{s}.err').read()
 for row in csv.reader(open(f'raw/{s}.csv')):
  tag,*fields=row
  if tag=='H':key=tuple(map(int,fields));assert key[0]==s;T={};W={};D=[]
  elif tag=='T':
   j,r,c,u=map(int,fields);T[j]=(r,c,u)
   assert c==((u>0)==(s%2^(r//2)^(r%2)))
  elif tag=='W':
   j,*v=map(int,fields);W[j]={v[i]:v[i+1:i+5] for i in range(0,len(v),5)}
  elif tag=='D':D.append((int(fields[0]),fields[1],list(map(int,fields[2:]))))
  else:
   assert tag=='S' and tuple(map(int,fields[:3]))==key
   analyze(key,T,W,D,fields)
assert counts['conditions']==512
with open('coverage.csv','x') as out:csv.writer(out).writerows(counts.items())
with open('effects.csv','x') as out:
 w=csv.writer(out);w.writerow('rule mode metric windows conditions seeds left right base bothRemoved diff low high eligible'.split())
 for (rule,mode),g in sorted(groups.items()):
  for i,label in enumerate(columns):
   n=nc=0;d=defaultdict(list)
   for key,items in g.items():
    xs=[v[i] for v in items if v[i,0]>=0]
    if xs:n+=len(xs);nc+=1;d[key[0]].append(avg(xs))
   if len(d)<2:continue
   a=100*np.array([avg(x) for x in d.values()])
   diff=a[:,0]-a[:,1];m=diff.mean();e=3.2*diff.std(ddof=1)/len(d)**.5
   w.writerow([rule,mode,label,n,nc,len(d),*avg(a),m,m-e,m+e,int(len(d)>=40 and n>=100)])
