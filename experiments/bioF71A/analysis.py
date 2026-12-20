import csv, numpy as np,pandas as pd
from collections import defaultdict,Counter
from pathlib import Path
def ceiling(vals,truth):
 d=defaultdict(Counter)
 for a,b in zip(vals,truth):d[a][b]+=1
 return sum(max(row.values()) for row in d.values())*12.5
stats=[];pairs=[];events=[]
stages='h9 h13 cone raster counts score bit'.split()
for seed in range(25000,25032):
 root=Path('confirm')/str(seed); frames=defaultdict(list);log=defaultdict(list)
 for l in open(root.with_suffix('.frames')):
  t,r,k,*a=l.split();frames[int(t),int(r),k].append(list(map(int,a)))
 for l in open(root.with_suffix('.changes')):
  t,r,*a=map(int,l.split());log[t,r].append(a)
 for line in csv.reader(open(root.with_suffix('.csv'))):
  s,t,r,i,a,ab,b,wa,wb,pa,pf,net,active,linked,od=map(int,line);assert seed==s
  goal=(9 if r else 6)+16*(9 if seed%2 else 6)
  truth=[(goal>>j)&1 for j in range(8)]
  for phase,pred in zip('IAF',[i,pa,pf]):
   v=frames[t,r,phase];assert [z[0] for z in v]==list(range(8))
   scores=[z[1] for z in v]; bits=[int(m>0) for m in scores];assert pred==sum(c<<j for j,c in enumerate(bits))
   raster=[z[2] for z in v]
   counts=[tuple(((z>>(8*j))&255).bit_count() for j in range(8)) for z in raster]
   reps={'h'+str(j):[z[j-6] for z in v] for j in range(9,22)}
   reps.update(cone=[z[16] for z in v],raster=raster,counts=counts,score=scores,bit=bits)
   for l,h in zip(stages,stages[1:]):
    assert len(set(zip(reps[l],reps[h])))==len(set(reps[l]))
   upper={k:ceiling(q,truth) for k,q in reps.items()}
   J=12.5*(8-(pred^goal).bit_count())
   category='variable'
   if pred in [0,255]:
    category='silence' if max(raster)==0 else 'saturation' if min(raster)==2**64-1 else 'ties' if set(scores)=={0} else 'fixed_score' if len(set(scores))==1 else 'same_side'
   stats.append(dict(seed=s,type=t,rev=r,phase=phase,category=category,pred=pred,constant=int(pred in [0,255]),J=J,G=100-upper['raster'],R=upper['raster']-upper['bit'],D=upper['bit']-J,**upper,**{'n'+k:len(set(q)) for k,q in reps.items()}))
   for kind,rows in [('context',[(j,j+2) for j in (0,1,4,5)]),('cue',[(j,j+1) for j in (0,2,4,6)]),('task',[(j,j+4) for j in range(4)])]:
    for j,k in rows:
     eq={h:int(q[j]==q[k]) for h,q in reps.items()}
     assert all(eq['h'+str(u)]<=eq['h'+str(u+1)] for u in range(9,21))
     pairs.append(dict(seed=s,type=t,rev=r,phase=phase,kind=kind,row=j,opp=int(truth[j]!=truth[k]),first=next((u for u in range(9,22) if eq['h'+str(u)]),-1),**eq))
  path=log[t,r];assert len(path)==128 and path[-1][-1]==ab
  diff=set();total=0
  for j,(step,row,correct,n,*q) in enumerate(path):
   assert step==j and len(q)==n+1 and len(set(q[:-1]))==n
   diff.symmetric_difference_update(q[:-1]);total+=n
  assert total==wb and len(diff)==net and 0<=linked<=active<=net
  b0=4-((pa^goal)>>4).bit_count()
  events.append(dict(seed=s,type=t,rev=r,A=a.bit_count(),AB=ab.bit_count(),B0=b0,B=b.bit_count(),Bplus=int(b.bit_count()>b0),writes=wb,net=net,active=active,linked=linked,outdiff=od,always=int(all(p[-1]==a for p in path)),final=int(a==ab),eligible=int((pa&15) not in [0,15] and a.bit_count()>=3)))
x=pd.DataFrame(stats);p=pd.DataFrame(pairs);e=pd.DataFrame(events)
assert len(x)==384 and not x.duplicated(['seed','type','rev','phase']).any() and len(e)==128
assert (x[['G','R','D']].min()>=0).all()
e['strong']=e.eligible*e.always*e.Bplus*(e.active>0)
x.to_csv('stages.csv',index=False);e.to_csv('stability.csv',index=False)
print(x.groupby('phase')[stages+['G','R','D','J']].mean().round(3).to_string())
print(x.groupby(['phase','type'])[['G','R','D','J']].mean())
for k in 'IAF':
 y=x[x.phase==k]
 v=(y.G-y.R).groupby(y.seed).mean();print(k,'G-R',v.mean(),v.mean()-2.4*v.sem(),v.mean()+2.4*v.sem())
 if k=='I':
  for u in ['pred']+['n'+h for h in stages]:assert y.groupby(['seed','type'])[u].nunique().max()==1
  y=y[y.rev==0]
  v=y.groupby('seed').constant.mean()*100;print('I constant',v.mean(),v.mean()-2.04*v.sem(),v.mean()+2.04*v.sem())
 print(k,len(y),y.category.value_counts().to_dict(),'constant by stage',(y[['n'+h for h in stages]]==1).sum().to_dict())
z=p.groupby(['phase','kind'])[[c for c in p.columns if c in reps]].mean()*100
print(z[stages].round(2).to_string());z.to_csv('collisions.csv')
p.groupby(['phase','kind','first']).size().to_csv('mergers.csv')
for label,f in [('eligible',e.eligible==1),('perfect',e.A==4)]:
 y=e[f];print(label,len(y),'active',sum(y.active>0),'active & final same',sum((y.active>0)&y.final.eq(1)),'active & always',sum((y.active>0)&y.always.eq(1)),'strong',sum(y.strong))
print(e[e.strong==1].to_string(index=False))
