import csv
from pathlib import Path
from statistics import mean,stdev
from collections import Counter
seeds=range(103000,103064)
arms='W WR H D C CR'.split()
G={}
assert Path('ref.csv').read_bytes()==Path('replayed.csv').read_bytes()
print('replay',len(Path('ref.csv').read_text().splitlines()))
for seed in seeds:
    with open(f'raw/{seed}.csv') as f:
        rows=list(csv.reader(f))
    assert len(rows)==72
    for s,a,p,e,t,*r in rows:
        assert int(s)==seed and a in arms
        k=(seed,a,p,int(e),t)
        assert k not in G
        v=list(map(int,r))
        hits,strict,last,tp,fp,fn,w,d,m,reset,rl=v
        assert 0<=strict<=hits<=4 and 0<=last<=2 and tp+fn==96 and fp<=288
        assert 0<=m<=w+d
        if a not in ('WR','CR'):assert not m
        if a=='D':assert not w
        if a in ['W','WR','H']:assert not d
        if not int(e):assert not w+d
        if not d and p!='B':assert (reset,rl)==(hits,last)
        G[k]=v
def record(s,a,p='A',t=None,e=512):
    return G[s,a,p,e,t or p]
for s in seeds:
    for a in arms:
        for p in 'AX':
            assert record(s,a,p,e=0)==record(s,'W',p,e=0)
        assert record(s,a,'B','A',0)[:6]==record(s,a)[:6]
        for p in 'AXB':
            for e in (0,64,512):
                v=record(s,a,p,e=e)
                if p=='B':assert v[6:9]==record(s,a,'B','A',e)[6:9]
                if e:assert all(x>=y for x,y in zip(v[6:9],record(s,a,p,e=0 if e==64 else 64)[6:9]))
def score(v):
    h,st,l,tp,fp,fn,w,d,m,r,rl=v
    return dict(item=25*h,strict=25*st,full=100*(h==4),end=100*(l==2),f1=200*tp/(2*tp+fp+fn),w=w,d=d,moved=m,reset=25*r,resetEnd=100*(rl==2))
cs={}
for s in seeds:
    for a in arms:
        row={'seed':s,'arm':a}
        for pref,p,t in [('A','A','A'),('X','X','X'),('old','B','A'),('new','B','B')]:
            for e in (0,64,512):
                for k,v in score(record(s,a,p,t,e)).items():
                    row[f'{pref}{e}_{k}']=v
        row['both']=min(row['old512_full'],row['new512_full'])
        cs[s,a]=row
with open('cases.csv','w') as f:
    w=csv.DictWriter(f,list(row));w.writeheader();w.writerows(cs.values())
def col(a,k):return [cs[s,a][k] for s in seeds]
for a in arms:
    print(a)
    for p in ['A','X','old','new']:
        print(p,*[round(mean(col(a,f'{p}{e}_item')),3) for e in [0,64,512]],*[(k,round(mean(col(a,f'{p}512_{k}')),3)) for k in ['strict','f1','w','d','moved','reset','resetEnd']], 'full/end n',*[sum(col(a,p+'512_'+k))//100 for k in ['full','end']])
    good=[cs[s,a] for s in seeds if cs[s,a]['A512_full']]
    print('retained',sum(r['old512_full']//100 for r in good),'of',len(good),'both',sum(col(a,'both'))//100)
    print('X examples fail/success',*[next((s for s in seeds if cs[s,a]['X512_end']==v),None) for v in (0,100)])
def test(a,b,k,limit=0):
    v=col(a,k)
    if b:v=[x-y for x,y in zip(v,col(b,k))]
    m=mean(v);h=3.5*stdev(v)/8
    n=sum(bool(x) for x in v)
    result=0 if b and n<8 else int(m-h>limit)-int(m+h<limit)
    print('test',a,b or 'absolute',k,limit,n,*[round(x,6) for x in (m,m-h,m+h)],result)
    return result
def verdict(name,*flags):
    print(name,'reject' if -1 in flags else 'support' if min(flags)==1 else 'open')
verdict('replication',test('W',None,'A512_item',85),test('W','WR','A512_item'),test('W','WR','A512_f1'))
verdict('timing',*[test('C',b,k,c) for b in ['W','CR'] for k,c in [('X512_end',0),('X512_item',-5)]])
verdict('sequential',*[test('C',b,'both') for b in ['W','CR']])
for k in ['X512_end','X512_full','both']:
    print(k,Counter(tuple(cs[s,a][k]//100 for a in ('W','C','CR')) for s in seeds))
