import csv,glob,statistics as st, math
from collections import defaultdict
pc=int.bit_count
states=defaultdict(list); paths=defaultdict(dict)
for s in range(38000,38128):
 assert not open(f'paired/{s}.err').read()
 for r in csv.reader(open(f'paired/{s}.csv')):
  if r[0]=='D':
   seed,t,v,j,n,k,orig,p,*u=map(int,r[1:])
   assert seed==s and 0<k<n and len(u)==4
   def score(x):return (pc(x)/8,int(x%16==orig%16 and pc(x//16)>pc(orig//16)),int(pc(x%16)<pc(orig%16)))
   states[s,t,v].append(score(p)+tuple(map(st.mean,zip(*map(score,u)))))
  else:
   seed,t,v=map(int,r[:3]);A,B,a,b,err,w,net,act,aw,debt,late=map(int,r[4:-1])
   assert seed==s and len(r[-1])==128 and int(r[-1][-1],16)==a
   strong=int(pc(A)>=3 and all(int(l,16)==A for l in r[-1]) and pc(b)>pc(B) and act>0)
   paths[s,t,v][r[3]]=((pc(a)+pc(b))/8,strong,pc(a)/4,pc(b)/4,w,debt,late,A,B,aw)
assert len(paths)==512
for x in paths.values():
 assert len(x)==3 and len(set(v[7:] for v in x.values()))==1
 assert x['Q'][4]+x['Q'][5]==x['P'][4]
print('diagnostic events conditions seeds',sum(map(len,states.values())),len(states),len({k[0] for k in states}))
print('conditions exact total, exact timing',*[sum(x['Q'][i]==0 for x in paths.values()) for i in [5,6]])
def compare(title,pairs):
 d=defaultdict(list)
 for key,(a,b) in pairs.items():d[key[0]].append((a,b))
 v=[tuple(map(st.mean,zip(*xs))) for xs in d.values()]
 diff=[a-b for a,b in v];m=st.mean(diff);h=3.2*st.stdev(diff)/math.sqrt(len(diff))
 print(title,*[round(i,7) for i in [*map(st.mean,zip(*v)),m,m-h,m+h]])
print('metric P control difference low high')
for i,label in enumerate(['J','joint','loss']):
 compare('diag '+label,{k:tuple(st.mean(x[j] for x in a) for j in [i,i+3]) for k,a in states.items()})
for arm in 'IQ':
 for i,label in enumerate(['J','strong','A','B','writes']):
  compare(arm+' '+label,{k:(x['P'][i],x[arm][i]) for k,x in paths.items()})
