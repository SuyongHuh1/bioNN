import csv,glob,statistics as st,collections as c,math
counts=c.defaultdict(list);cases={};tot=c.Counter()
for f in sorted(glob.glob('raw/*.csv')):
 for row in csv.reader(open(f)):
  if row[0]=='K':continue
  if row[0]=='H':
   s,v,h,t,u,a,w,b=map(int,row[1:])
   continue
  i,m,score,*d=map(int,row)
  eq=(score>0)==(b>0)
  if not m:
   assert d[:9]==[0]*8+[1]
   rec=any(d[j:j+3]==[0]*3 for j in range(9,20))
   assert rec==(sum(d[-3:])==0)
   if t==128 and h==u and not eq and (b>0)==(v^(a//2)^(a%2)):
    cases.setdefault('flip',(s,v,h,a,i,b,score,d[-3:]))
   if t==128 and h==u and eq and d[-1]>=80 and (b>0)==(v^(a//2)^(a%2)):
    cases.setdefault('stable',(s,v,h,a,i,b,score,d[-3:]))
   counts[s,t,h==u].append((rec,eq))
   single=[]
  elif m<15:single.append(eq)
  else:
   assert len(single)==4
   tot['break']+=all(single) and not eq
   tot['restore']+=not all(single) and eq
assert (tot['break']==17 and tot['restore']==19)
print(cases,tot)
for r in csv.DictReader(open('results.csv')):
 if r['metric'] not in ['Pstate','Pbit']:continue
 j=int(r['metric']=='Pbit');t=int(r['step'])
 def avg(s,k,h):
  x=counts[s,k,h];assert len(x)==128
  return 100*sum(y[j] for y in x)/len(x)
 for name,k,h in [('initial',0,False),('trained',t,True),('other',t,False)]:
  assert abs(st.mean(avg(s,k,h) for s in range(89000,89064))-float(r[name]))<5.1e-7
 d=[avg(s,t,True)-avg(s,t,False) for s in range(89000,89064)]
 m=st.mean(d);e=3.5*st.stdev(d)/8
 for a,b in zip(['diff','low','high'],[m,m-e,m+e]):assert abs(float(r[a])-b)<5.1e-7
 print(r['metric'],t,m,e)
