import csv
total=0
for seed in [30000,30001]:
 ref=list(csv.reader(open(f'../bioF72B/raw/{seed}.csv')))
 cur=list(csv.reader(open(f'dev/{seed}.csv')))
 assert [r for r in ref if r[0] in ('S','E')]==[r for r in cur if r[0] in ('S','E')]
 edges={}
 with open(f'../bioF72B/raw/{seed}.edges') as f:
    for r in ref:
        if r[0]=='R' and r[6]=='0':
            for _ in range(int(r[7])):
                q,hit,ans,*_=f.readline().split(',')
                edges[tuple(r[1:6])+(q,)]=int(ans)
    assert not f.read()
 for r in cur:
    if r[0]!='D':continue
    for i,scale in [(9,3),(12,1)]:
        direction=1 if abs(int(r[i+1]))==1 else -1
        assert int(r[19+scale*direction])==edges[tuple(r[1:6])+(r[i],)]
        total+=1
assert total>0
print('8 starting states matched, original flip checks',total)
