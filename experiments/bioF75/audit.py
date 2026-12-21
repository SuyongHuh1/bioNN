import csv,glob,statistics as st
from collections import defaultdict,Counter
tab=defaultdict(lambda:defaultdict(list)); counts=Counter()
ref={(r['rule'],r['mode'],r['metric']):r for r in csv.DictReader(open('effects.csv'))}
pc=lambda x:bin(x).count('1')
for file in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(file)):
  if r[0]=='H':key=tuple(map(int,r[1:]));ts=[];data=[];obs={}
  if r[0]=='T':ts.append(tuple(map(int,r[2:])))
  if r[0]=='D' and r[2]!='U':data.append(r)
  if r[0]=='W':
   j=int(r[1]);obs[j]=[]
   for n in range(2,len(r),5):
    q,w,d,f,e=map(int,r[n:n+5])
    counts['proposals']+=1
    if e or j>124:continue
    counts['complete']+=1
    pos=sum(c*2**k for k,(_,c,_) in enumerate(ts[j:j+4]))
    hit=pc(f&pos);neg=pc(f)-hit
    counts['repeatF']+=hit>=2
    counts['alsoWrong']+=hit>=2 and neg>0
    obs[j].append((q,d,hit,neg))
  if r[0]!='S':continue
  expected={}
  for j,entries in obs.items():
   for rule in 'RS':
    strata=defaultdict(lambda:[0,0])
    for q,d,h,n in entries:
     if rule=='R' and h:strata[d][h<2]+=1
     if rule=='S' and h+n:strata[d,h+n][h<=n]+=1
    k=sum(min(a,b) for a,b in strata.values())
    if k:expected[j,rule]=k
  for record in data:
   rule=record[2];j=int(record[1]);k=int(record[3])
   assert expected.pop((j,rule))==k
   base,x,y,none,l,r,both=map(int,record[-7:])
   keep=set(range(8))-{4+row for row,c,_ in ts[j:j+4]}
   for mode,a,b,z in [('one',x,y,none),('group',l,r,both)]:
    if mode=='group' and k<2:continue
    outside=lambda v:sum((v>>i)&1 for i in keep)/len(keep)
    ok=lambda v:int(v%16==base%16 and pc(v//16)>pc(base//16))
    tab[rule,mode][key].append([outside(a)-outside(b),ok(a)-ok(b),a==b,outside(a)==outside(b),ok(a) or ok(b),max(ok(a),ok(b),ok(z)),ok(z) and not(ok(a) or ok(b)),a==b==base and z!=base,abs(outside(a)-outside(b)),ok(a)!=ok(b)])
  assert not expected
for name,v in csv.reader(open('coverage.csv')):
 if name in counts:assert int(v)==counts[name]
print(dict(counts))
out=csv.writer(open('opportunity.csv','x'));out.writerow('rule mode windows same_mask tie_outside any_joint any_incl_drop_both only_drop_both silent_pair mean_abs_outside unique_joint'.split())
for (rule,mode),g in sorted(tab.items()):
 seeds=defaultdict(list)
 for key,rows in g.items():seeds[key[0]].append(list(map(st.mean,zip(*rows))))
 values=[list(map(st.mean,zip(*v))) for v in seeds.values()]
 for i,label in enumerate(['outside','joint']):
  t=ref[rule,mode,label];a=[100*x[i] for x in values];m=st.mean(a);e=3.2*st.stdev(a)/len(a)**.5
  assert all(abs(float(t[c])-v)<1e-8 for c,v in zip(['diff','low','high'],[m,m-e,m+e]))
 out.writerow([rule,mode,sum(map(len,g.values())),*[100*st.mean(x) for x in list(zip(*values))[2:]]])
print('8 primary contrasts and R/S matching counts passed')
