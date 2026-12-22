import csv
from statistics import mean,stdev,median
from pathlib import Path
from collections import Counter
assert Path('ref.csv').read_bytes()==Path('dev.csv').read_bytes()
data={}
for seed in range(102000,102032):
    with open(f'raw/{seed}.csv') as f:
        for row in csv.reader(f):
            s,t,r,a,l,*x=map(int,row)
            assert s==seed and t in (0,5) and r==seed//2%2 and (s,t,a,l) not in data
            assert all(0<=v<16 for v in x[:2])
            data[s,t,a,l]=x
assert len(data)==1920
def score(x):return 12.5*sum(bin(v).count('1') for v in x[:2])
cases={}
arms=['W','D','C','DR','CR']
for s in range(102000,102032):
    for t in (0,5):
        cap=min(sum(data[s,t,a,4096][2:4]) for a in range(5))
        for a,name in enumerate(arms):
            g={l:data[s,t,a,l] for l in [0,128,1024,4096,-1,-2]}
            assert g[0]==data[s,t,0,0]
            d=dict(seed=s,type=t,arm=name)
            for i,l in enumerate([0,128,1024,4096]):
                v=g[l]
                assert len(v)==9 and v[4]==v[5]<=l and max(v[6:8])<=v[4]*2
                if v[4]<l:assert score(v)==100
                if i:
                    assert all(y>=x for x,y in zip(prev[2:],v[2:]))
                    if score(prev)==100:assert v[:4]==prev[:4] and v[6:]==prev[6:]
                prev=v
                d['J'+str(l)]=score(v)
            w=sum(v[2:4])
            b,z=g[-1],g[-2]
            assert len(b)==len(z)==4 and b[2]==cap and b[3]<=cap<=w and 0<=v[-1]<=w
            if w==cap:assert b[3]==w and b[:2]==v[:2]
            if not v[-1]:assert z[:2]==g[0][:2] and z[2:]==v[:2]
            if v[-1]==w:assert z[2:]==g[0][:2] and z[:2]==v[:2]
            if a==0:assert v[-1]==0
            if a in (1,3):assert v[-1]==w
            d.update(success=int(score(v)==100),errors=v[6],seen=v[4]*2,writes=w,delay=v[-1],cap=cap,used=b[3],Jcap=score(b),resetW=score(z),resetD=score(z[2:]),hit=v[7] if score(v)==100 else '')
            cases[s,t,name]=d
with open('cases.csv','w') as f:
    out=csv.DictWriter(f,list(d))
    out.writeheader()
    out.writerows(cases.values())
print('presentations',sum(x['seen'] for x in cases.values()))
for name in arms:
    group=[x for x in cases.values() if x['arm']==name]
    print(name,len(group),'8/8',sum(x['success'] for x in group))
    for k in list(d)[3:-1]:
        print(k,round(mean(x[k] for x in group),4),end=' ')
    print()
    print('end',sorted(Counter(x['J4096'] for x in group).items()))
def diff(a,b,k):
    v=[mean(cases[s,t,a][k]-cases[s,t,b][k] for t in (0,5)) for s in range(102000,102032)]
    if k=='success':v=[x*100 for x in v]
    m=mean(v);h=3.5*stdev(v)/len(v)**.5
    nz=sum(x!=0 for x in v)
    flag=0 if nz<8 else int(m>h)-int(m< -h)
    print(a,b,k,nz,round(m,5),round(m-h,5),round(m+h,5),flag)
    return flag
for a,b in [('C','W'),('C','CR'),('D','DR')]:
    flags=[diff(a,b,k) for k in ('J4096','success')]
    print('decision','reject' if -1 in flags else 'support' if min(flags)==1 else 'open')
    pairs=[(x,cases[s,t,b]) for (s,t,n),x in cases.items() if n==a]
    print('paired',Counter((x['success'],y['success']) for x,y in pairs))
    for sign in [-1,1]:
        x,y=max(pairs,key=lambda z:sign*(z[0]['J4096']-z[1]['J4096']))
        print('extreme',x['seed'],x['type'],x['J4096'],y['J4096'])
