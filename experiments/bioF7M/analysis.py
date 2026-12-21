import numpy as np, csv,collections,glob
def read(p):return csv.DictReader(open('small/'+p+'.csv'))
out=csv.writer(open('summary.csv','x'));out.writerow('suite arm metric n mean'.split())
tests=csv.writer(open('tests.csv','x'));tests.writerow('suite comparison metric n diff low high'.split())
def report(suite,names,data,pairs,ns=128):
 for arm,x in data.items():
  assert len(x)%ns==0
  data[arm]=a=np.asarray(x,float).reshape(ns,-1,len(names)).mean(1)
  if arm=='interaction':continue
  for k,y in zip(names,a.mean(0)):out.writerow([suite,arm,k,ns,y])
 for a,b in pairs:
  d=data[a]-data[b];lab=a+'-'+b
  if a=='interaction':lab='MC-M-C+I'
  for k,m,h in zip(names,d.mean(0),3.2*d.std(0,ddof=1)/np.sqrt(ns)):
   tests.writerow([suite,lab,k,ns,m,m-h,m+h])
def collect():return collections.defaultdict(list)
D=collect()
for r in read('task'):
 a,b,i,p=[int(r[k])/8 for k in ('a','b','initial','pre')]
 D[r['arm']].append([i,i==1,p,a,b,(a+b)/2,int(r['stable']),int(r['perfect']),a-i,b-p])
report('task','initial acquired pre A B J stable perfect loss gain'.split(),D,[('BPI','SP'),('SI','SGD'),('SI','shuffle'),('M','E'),('C','E'),('MC','E'),('MC','M'),('MC','C'),('MC16','MC')])
D=collect()
for r in read('recall'):
 D[r['arm']].append([int(r['writes']),int(r['hits']),float(r['target']),float(r['novel']),float(r['target'])-float(r['novel'])])
report('recall','writes hits target novel gap'.split(),D,[('recall','all'),('recall','random')])
D=collect()
for r in read('chip'):D[r['stop']+r['drift']].append([float(r[k]) for k in ['high','reverse','end','retained']])
report('chip','high reverse end retained'.split(),D,[('11','01'),('11','10'),('10','00')])
for t in ['200','300']:
 D=collect()
 for r in read('binary'):
  if r['step']==t:
   D['gate'].append([r['gate'],r['writes']]);D['all'].append([r['all'],t])
 report('binary'+t,['overlap','writes'],D,[('gate','all')],1000)
D=collect()
for s in range(36000,36128):
 rows=list(csv.reader(open(f'raw/{s}.csv')))
 assert len(rows)==24 and not open(f'raw/{s}.err').read()
 for i,r in enumerate(rows):
  assert r[:4]==[str(s),str(i//12*5),str(i//6%2),['I','H','P','M','C','MC'][i%6]]
  A,B,a,b,err,w,net,act,aw,ar,back=map(int,r[4:-1]);path=r[-1]
  assert len(path)==128 and int(path[-1],16)==a and act<=net<=w and ar<=aw and back<=w
  pc=int.bit_count
  elig=pc(A)>=3;up=pc(b)>pc(B);cont=path==format(A,'x')*128
  final=elig and a==A and up and act>0
  D[r[3]].append([(pc(a)+pc(b))/8,final and cont,final,pc(A)/4,elig,pc(a)/4,pc(b)/4,up,elig and cont,aw,w,back,act,pc(B)/4,elig and a==A])
D['interaction']=np.array(D['MC'],float)-np.array(D['M'])-np.array(D['C'])+2*np.array(D['I'])
report('bio','J strong final initial eligible A B up continuous writesA writesB restores active pre same'.split(),D,[(a,b) for a in ['P','M','C','MC'] for b in ['I','H']]+[('interaction','I')])
