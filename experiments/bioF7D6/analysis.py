import csv,glob,statistics as st,math,collections
from functools import reduce
from operator import and_
D=collections.defaultdict(dict);skip=set()
for f in sorted(glob.glob('raw/*.csv')):
 for r in csv.reader(open(f)):
  t,s=r[:2]
  if t=='SKIP':skip.add(int(s));continue
  c=int(r[2]);v,a=r[3:5] if t=='R' else r[3:5][::-1]
  k=int(s),c,a,int(v)
  name=t+(r[5] if t in 'PS' else '')
  assert name not in D[k]
  D[k][name]=r[5:]
seeds=sorted(set(range(85000,85064))-skip)
levels=[40,204,512,1024,2048]
arms=['dup16','div16']
assert set(D)=={(s,c,a,v) for s in seeds for c in [0]+levels+[-x for x in levels] for a in arms for v in [0,1]}
bc=int.bit_count
def ratio(x,y):return 100*x/y if y else None
def diff(x,y):return x-y if None not in (x,y) else None
def mean(z):
 z=[x for x in z if x!=None]
 return st.mean(z) if z else None
def band(name,z):
 z=[x for x in z if x!=None];n=len(z);nz=sum(x!=0 for x in z)
 if n<2:print(name,n);return
 m=mean(z);h=3.5*st.stdev(z)/math.sqrt(n)
 print(name,n,nz,*[round(x,4) for x in (m,m-h,m+h)],'desc' if n<32 or nz<10 else '+' if m>h else '-' if m< -h else '?')
R={};grows=[]
for key,d in sorted(D.items()):
 s,c,a,v=key
 a0,A,B,af,bf,wa,wb,slow,aa,ab,ba,bb,const,*sc=map(int,d['R'][:-1])
 p=[int(x,16) for x in d['R'][-1]]
 assert len(p)==128 and p[-1]==af
 new=A&~a0
 keep=bc(reduce(and_,p,new));nb=bc(bf&~B)
 z=R[key]=dict(J=12.5*(bc(af)+bc(bf)),C=12.5*(keep+nb),A=25*bc(A),Af=25*bc(af),Bf=25*bc(bf),newA=25*bc(new),keep=25*keep,end=25*bc(af&new),newB=25*nb,netB=25*(bc(bf)-bc(B)),perfect=100*(af==bf==15),const0=100*const,constA=100*(len({x>0 for x in sc})==1),wA=wa,wB=wb)
 for t in ('0','64','128','256'):
  _,i,u,j,w,distinct,disagree=map(int,d['S'+t])
  z['act'+t]=ratio(i,u);z['union'+t]=u;z['side'+t]=ratio(j,w);z['patterns'+t]=distinct;z['disagree'+t]=12.5*disagree
 n,i,u,j,w,l,h=map(int,d['E'])
 z.update(valid=n,edit=ratio(i,u),early=ratio(j,w),late=ratio(l,h),dAct=diff(z['act256'],z['act0']),dEdit=diff(ratio(l,h),ratio(j,w)))
 mid=int(d['P64'][1]);m=mid&A&~a0
 assert mid==int(d['P128'][1])
 qs=[]
 for t in ['64','128']:
  q,vals=[],[]
  for item in d['P'+t][2:]:
   index,mask=map(int,item.split(':'));q.append(index);vals.append(bc(m&~mask))
  qs.append(q);n=len(vals)//2
  assert len(vals)==n*2 and n<=8
  z['risk'+t]=ratio(sum(vals[:n]),n*bc(m));z['random'+t]=ratio(sum(vals[n:]),n*bc(m))
 assert qs[0]==qs[1]
 z['dRisk']=diff(z['risk128'],z['risk64']);z['dRandom']=diff(z['random128'],z['random64']);z['extra']=diff(z['dRisk'],z['dRandom'])
 if 'G' not in d:continue
 idx=int(d['G'][0]);scores={}
 for item in d['G'][1:]:
  tag,*vec=map(int,item.split(':'));assert len(vec)==8 and tag not in scores;scores[tag]=vec
 edges=[q for q in scores if q>=0]
 assert len(edges)>=2
 def mask(vec):return sum(((x>0)==((v if i<4 else s%2)^(i//2%2)^(i%2)))<<i for i,x in enumerate(vec))
 o=mask(scores[-2]);y=mask(scores[-1])
 assert o%16==(p[idx-1] if idx else A) and y%16==p[idx]
 def flags(x):
  loss=bool((o&15)&~x);gain=bc(x>>4)>bc(o>>4)
  return loss,gain,gain and not loss
 full=flags(y);solo=[flags(mask(scores[q])) for q in edges]
 only=[int(x and not any(col)) for x,col in zip(full,zip(*solo))]
 pred=mask([sum(scores[q][i] for q in edges)-(len(edges)-1)*scores[-2][i] for i in range(8)])
 mixed=len({q//2048 for q in edges})==2
 area=[flags(mask(scores[q]))[2] for q in [-3,-4]]
 grows.append([*key,idx,o,y,pred,len(edges),*map(int,full),*only,int(only[2] and not flags(pred)[2]),int(mixed),int(mixed and full[2]),int(mixed and full[2] and not any(area))])
keys=['seed','cross','arm','rev']
with open('metrics.csv','w') as f:
 w=csv.writer(f);w.writerow(keys+list(z))
 for k,r in R.items():w.writerow([*k,*r.values()])
cols='step before after add n L G U onlyL onlyG onlyU missedU mixed mixedU needBothAreas'.split()
with open('events.csv','w') as f:
 w=csv.writer(f);w.writerow(keys+cols);w.writerows(grows)
print('seeds',len(seeds),'skip',skip,'runs',len(R),'events',len(grows))
print('group',' '.join(cols[5:]))
for label,fn in [('all',lambda x:True),('zero',lambda x:x==0),('cross',lambda x:x>0),('internal',lambda x:x<0)]:
 t=[r for r in grows if fn(r[1])];print(label,len(t),*[sum(col) for col in list(zip(*t))[9:]])
print('D6')
levels2=[0]+levels+[-x for x in levels]
with open('groups.csv','w') as f:
 w=csv.writer(f);w.writerow(['arm','cross',*z])
 for a in ['all']+arms:
  for c in levels2:
   group=[r for k,r in R.items() if k[1]==c and a in ('all',k[2])]
   w.writerow([a,c,*[mean(r[j] for r in group) for j in z]])
def av(s,C,k):return mean(R[s,c,a,v][k] for c in C for a in arms for v in [0,1])
for name,x,y in [('mid-zero',levels[:-1],[0]),('max-zero',[2048],[0]),('mid-max',levels[:-1],[2048]),('cross-internal',levels,[-x for x in levels])]:
 for k in ('J','C','keep','newB'):band(name+' '+k,[av(s,x,k)-av(s,y,k) for s in seeds])
print('D8/9')
for k in ('dAct','dEdit','dRisk','dRandom','extra'):
 print('paths',sum(r[k]!=None for r in R.values()))
 band(k,[av(s,levels2,k) for s in seeds])
