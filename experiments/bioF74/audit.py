from collections import defaultdict
from statistics import mean,stdev
import glob,csv,math
D=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
counter=defaultdict(list)
pc=lambda x:bin(x).count("1")
for f in sorted(glob.glob("raw/*.csv")):
 for line in open(f):
  if line.startswith("S"):continue
  s,t,v,j,h,m,b,a,*w=map(int,line.strip().split(",")[1:])
  e=w[:-27]
  def score(x):
   return [pc(x)/8,int(x%16==b%16 and pc(x//16)>pc(b//16)),int(pc(x%16)<pc(b%16)),(x>>(4+h))%2,pc(x%16)/4,(pc(x//16)-(x>>(4+h))%2)/3]
  for i,name in enumerate('DNF'):
   picks=[x for l,x in zip(e[1::4],e[2::4]) if l>i]
   k=len(picks)
   g=w[len(e)+9*i:len(e)+9*i+9]
   if not g[0]&(16<<h):
    counter[name].append((s,t,v,j,h,m,k,b,a,g[0],sum(not x&(16<<h) for l,x in zip(e[1::4],e[3::4]) if l<=i)))
   if k==m or k==0:continue
   for mode,L,R in [('single',picks,e[2::4]),('group',g[:1],g[1:])]:
    if mode=='group' and k<2:continue
    left=list(map(score,L));right=list(map(score,R))
    for p,label in enumerate(['J','joint','loss','current','A','otherB']):
     D[name,mode,label][s][t,v].append(100*(mean(x[p] for x in left)-mean(x[p] for x in right)))
ref={(r['rule'],r['mode'],r['metric']):r for r in csv.DictReader(open('effects.csv'))}
for key,d in sorted(D.items()):
 x=[mean(mean(xs) for xs in y.values()) for y in d.values()]
 u=mean(x);h=3.1*stdev(x)/math.sqrt(len(x))
 if key in ref:
  for a,b in zip(['diff','low','high'],[u,u-h,u+h]):assert abs(float(ref[key][a])-b)<1e-8
 if key[1]=='group':print(*key,*[round(a,5) for a in [u,u-h,u+h]])
assert len(D)==36
print('12 primary and 18 secondary contrasts checked')
print('Current row failures: seed type rev step row m k base all selected damaging_single_drops')
for name in 'DNF':
 print(name,len(counter[name]),counter[name])
