import csv,statistics as st,math,itertools,sys
from pathlib import Path
from collections import Counter
assert Path('actual.csv').read_bytes()==Path('ref.csv').read_bytes()
ref={(int(r[0]),r[1],2*int(r[3]),r[4]):list(map(int,r[5:])) for r in csv.reader(open('ref.csv')) if r[2]=='B'}
assert len(ref)==1536
def first(it):
    return next((i for i,t in enumerate(it) if t),None)
def med(q):
    return st.median(q) if q else None
def test(name,k,n,cut):
    if n<2: print(name,'insufficient');return
    p=k/n;z=3.5;h=z*math.sqrt(p*(1-p)/(n-1))
    c=(k+z*z/2)/(n+z*z);w=z*math.sqrt(k*(1-p)+z*z/4)/(n+z*z)
    flag=0 if n<16 else int(p-h>cut)-int(p+h<cut)
    if k in (0,n) and c-w<=cut<=c+w:flag=0
    print(name,k,n,*[round(t,5) for t in (p,p-h,p+h,c-w,c+w)],flag)
cases=[]
for a in ['W','C','CR','H']:
 for s in range(103000,103064):
    d=[list(map(int,r)) for r in csv.reader(open(f'raw/{s}_{a}.csv'))]
    assert len(d)==1025
    for i,r in enumerate(d):
        assert i==r[0] and len(r)==7 and 0<=r[3]<=r[5]<=4 and 0<=r[4]<=r[6]<=4
        if i:
            assert all(x>=y for x,y in zip(r[1:3],d[i-1][1:3]))
            if r[1:3]==d[i-1][1:3]:assert r[3:]==d[i-1][3:]
    for t in (0,128,1024):
        for j,n in enumerate('AB'):
            v=ref[s,a,t,n]
            assert d[t][1:3]==v[6:8] and d[t][3+j]==v[1] and d[t][5+j]==v[0]
    for p,k in [('strict',3),('legacy',5)]:
        A=[r[k]==4 for r in d];B=[r[k+1]==4 for r in d]
        loss=first(not x for x in A) if A[0] else None
        gain=first(B)
        both=[x and y for x,y in zip(A,B)]
        start=first(both);runs=[len(list(g)) for v,g in itertools.groupby(both) if v]
        order='other'
        if A[0] and not B[0]:
            order='miss' if gain==None else 'before' if loss!=None and loss<gain else 'same' if gain==loss else 'kept'
        cases.append(dict(seed=s,arm=a,score=p,a0=int(A[0]),b0=int(B[0]),loss=loss,gain=gain,order=order,first=start,
          recovery=int(A[0] and loss!=None and any(both[loss+1:])),longest=max(runs,default=0),duration=sum(both),runs=len(runs),end=int(both[-1]),finalA=int(A[-1]),finalB=int(B[-1]),writes_at_loss=sum(d[loss][1:3]) if loss else None))
with open('cases.csv','w') as f:
    w=csv.DictWriter(f,list(cases[0]));w.writeheader();w.writerows(cases)
for p in ['strict','legacy']:
 for a in ['W','C','CR','H']:
    g=[r for r in cases if r['arm']==a and r['score']==p]
    def values(k):return [r[k] for r in g if r[k]!=None]
    counts=Counter(values('order'))
    ever=[r for r in g if r['first']!=None]
    temp=[r for r in ever if not r['end']]
    print(p,a,'A0',sum(values('a0')),'loss',len(values('loss')),med(values('loss')),'B0',sum(values('b0')),'gain',len(values('gain')),med([v for v in values('gain') if v]),'order',dict(counts))
    print('final A B',sum(values('finalA')),sum(values('finalB')),'writes_loss',med(values('writes_at_loss')),'ever/end',len(ever),sum(values('end')),'regained',sum(values('recovery')),'longest med/max',med([r['longest'] for r in ever]),max(values('longest')))
    if a=='W' and p=='strict':
        test('loss-first',counts['before'],sum(counts[k] for k in ['before','same','kept']),.5)
        test('transient',len(temp),64,.1)
    if ever:print('example',[(r['seed'],r['loss'],r['gain'],r['first'],r['longest']) for r in ever[:3]])
