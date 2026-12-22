import csv
from statistics import mean,median,stdev
from collections import defaultdict,Counter
from itertools import product
limits=[0,128,1024,4096,-1]
rows={}
for s in range(101000,101032):
    with open(f'raw/{s}.csv') as f:
        for line in csv.reader(f):
            if line[0]=='SKIP':
                print(line)
                continue
            seed,t,r,a,l,*x=map(int,line)
            key=(seed,t,r,a,l)
            assert seed==s and key not in rows and all(0<=v<=15 for v in x[:2])
            rows[key]=x
cases=[]
for s,t,r in product(range(101000,101032),[0,5],range(2)):
    if (s,t,r,0,0) not in rows:continue
    group=[[rows[s,t,r,a,l] for l in limits] for a in range(3)]
    assert group[0][0]==group[1][0]==group[2][0]
    W=min(sum(g[3][2:4]) for g in group)
    for a,g in enumerate(group):
        init,_,_,end,w=g
        assert len(w)==4 and w[2]==W and w[3] in [0,1]
        for i,x in enumerate(g[:-1]):
            assert len(x)==8 and x[4]==x[5]<=limits[i] and max(x[6:])<=2*x[4]
            if x[4]<limits[i]:assert x[:2]==[15,15]
            if i:
                y=g[i-1]
                assert all(b>=c for b,c in zip(x[2:],y[2:]))
                if y[:2]==[15,15]:assert x[:4]==y[:4] and x[6:]==y[6:]
        writes=sum(end[2:4])
        if writes==W:assert end[:2]==w[:2] and w[3]==0
        if W==0:assert init[:2]==w[:2]
        def score(x):return sum(bin(v).count('1') for v in x[:2])*12.5
        d=dict(seed=s,type=t,rev=r,arm=a,success=int(score(end)==100),errors=end[6],
               writes=writes,W=W,cut=w[3],hit=end[7] if score(end)==100 else '',seen=2*end[4])
        for l,x in zip(limits,g):
            d['J'+str(l)]=score(x)
            if l>=0:d['E'+str(l)]=x[6]
        cases.append(d)
assert len(rows)==5*len(cases) and len(cases)%3==0
with open('cases.csv','w') as f:
    writer=csv.DictWriter(f,cases[0].keys())
    writer.writeheader()
    writer.writerows(cases)
print('paths',len(cases),'presentations',sum(d['seen'] for d in cases))
for a in range(3):
    g=[d for d in cases if d['arm']==a]
    ok=[d for d in g if d['success']]
    print('R',a,'success',len(ok),'of',len(g),'zero W',sum(d['W']==0 for d in g),'cut',sum(d['cut'] for d in g))
    for k in ['J0','J128','J1024','J4096','J-1','E128','E1024','errors','writes','W']:
        print(k,round(mean(d[k] for d in g),4))
    for k,j in [('writes','J4096'),('W','J-1')]:
        print('net pp/1000',k,round(1000*sum(d[j]-d['J0'] for d in g)/sum(d[k] for d in g),4))
    print('pooled online before feedback, observed only',round(100*(1-sum(d['errors'] for d in g)/sum(d['seen'] for d in g)),4))
    if ok: print('median first hit, writes, errors',*[median(d[k] for d in ok) for k in ('hit','writes','errors')])
    print('end counts',sorted(Counter(d['J4096'] for d in g).items()))
triples=list(zip(cases[::3],cases[1::3],cases[2::3]))
print('R0 R1 R2',Counter(tuple(d['success'] for d in tri) for tri in triples))
status=[]
for a in (0,1):
    for k,sign in [('success',100),('errors',-1),('J-1',1),('J4096',1)]:
        diff=defaultdict(list)
        for tri in triples:
            diff[tri[2]['seed']].append(sign*(tri[2][k]-tri[a][k]))
        v=[mean(x) for x in diff.values() if len(x)==4]
        n=len(v)
        nz=sum(x!=0 for x in v)
        m=mean(v)
        h=3.5*stdev(v)/n**.5
        flag=0 if n<16 or nz<8 else int(m>h)-int(m< -h)
        print(a,k,n,nz,*[round(x,4) for x in (m,m-h,m+h)],flag)
        if k!='J4096':status.append(flag)
print('decision','reject' if -1 in status else 'support' if min(status)==1 else 'open')
for group in [lambda tri: not tri[2]['success'] and any(d['success'] for d in tri[:2]), lambda tri: not tri[2]['success']]:
    ex=next((t for t in triples if group(t)),None)
    if ex:print('failure',[(d['seed'],d['type'],d['rev'],d['arm'],d['J4096'],d['errors'],d['writes']) for d in ex])
