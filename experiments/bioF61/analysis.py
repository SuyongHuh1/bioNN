import csv,pathlib,pandas as pd
def rows(f):
 return [list(map(int,l.split())) for l in open(f)]
def safe(m):return m%16==15
pc=int.bit_count
cases=[];results=[];pairs=[]
for s,t,r,a,b,a0,b0,a1,b1,ad,bd in [list(map(int,l)) for l in csv.reader(open('cases.csv'))]:
 id=f'{s}_{t}_{r}';pref='raw/'+id+'.';main=ad==bd==15 and (a1,b1)!=(15,15) and (a0,b0)!=(15,15)
 start=a+16*b
 def gain(m):return max(0,pc(m)-pc(start)) if safe(m) else 0
 single=rows(pref+'single')
 assert len(set(i for i,m,v in single))==len(single)
 cases.append(dict(id=id,main=main,B=pc(b),valid=len(single),active=sum(v>0 for i,m,v in single),improve=sum(gain(m)>0 for i,m,v in single),neutral=sum(m==start for i,m,v in single),swap=sum(safe(m) and pc(m)==pc(start) and m!=start for i,m,v in single),direct=sum(m==255 for i,m,v in single)))
 for i,loc,q,p,u,v,m,link,sync in rows(pref+'pairs'):
  pairs.append(dict(id=id,main=main,local=loc,use=gain(m)>0,joint=gain(m)>max(gain(u),gain(v)),only=gain(m)>0 and not(gain(u) or gain(v)),bothbreak=gain(m)>0 and not safe(u) and not safe(v),link=link,sync=sync>0))
 for name,k,st,en,be,n,sec,ac,steps,extra in csv.reader(open(pref+'csv')):
  st,en,be,n,ac,steps,extra=map(int,[st,en,be,n,ac,steps,extra]);assert st==start and name==id
  path=rows(pref+k+'.path');assert len(path)==ac
  proposals=rows(pref+k);assert len(proposals)==n
  tail=[l for l in path if l[0]//512==(n-1)//512];assert len(tail)==steps
  prev=start;damage=neutral=swap=loss=blocked=0;w=set(map(int,open('../bioF60/confirm/'+id+'.A').read().split()))
  for j,q,p,m,l,h in tail:
   assert proposals[j]==[q,p,m,1]
   if k!='R':assert safe(m)
   if k in 'SN':assert pc(m)>=pc(prev)+(k=='S')
   if not safe(m):damage+=1
   if m==prev:neutral+=1
   if pc(m)==pc(prev) and m!=prev:swap+=1
   if pc(m>>4)<pc(prev>>4):loss+=1
   if p>=0 and en==255:
    assert l>=0 and h>=0
    if not safe(l) and not safe(h):blocked+=1
   prev=m; w.symmetric_difference_update([q] if p<0 else [q,p])
  assert prev==en and w==set(map(int,open(pref+k+'.end').read().split()))
  results.append(dict(id=id,main=main,mode=k,success=en==255,best=pc(be),n=n,seconds=float(sec),steps=steps,damage=damage,neutral=neutral,swap=swap,loss=loss,blocked=blocked,replay_extra=extra))
c=pd.DataFrame(cases);d=pd.DataFrame(results);p=pd.DataFrame(pairs)
assert len(d)==102 and d.groupby('id')['mode'].nunique().min()==6
c=c.set_index('id').join(d.pivot(index='id',columns='mode',values='success').astype(int))
c['safe1']=c[['S','N','F']].max(axis=1)
c.to_csv('summary.csv');d.to_csv('paths.csv',index=False)
print(c.to_string());print(c.groupby('main').sum().to_string())
print(d[d.main&d.success].to_string(index=False))
print('cost',d.n.sum(),d.seconds.max(),d.replay_extra.sum())
print(p.groupby(['main','local']).agg({'id':'size','use':'sum','joint':'sum','only':'sum','bothbreak':'sum','link':'sum','sync':'sum'}))
p.groupby(['id','local']).agg({'use':['size','sum'],'joint':'sum','only':'sum','bothbreak':'sum','link':'sum','sync':'sum'}).to_csv('pairs.csv')
print(p[p.main].groupby(['link','sync']).joint.agg(['size','sum']))
