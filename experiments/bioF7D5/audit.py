"""마스크를 문항 집합으로 풀어 짝차와 집단 진단을 검산한다."""
import csv, math, statistics as st
from pathlib import Path
D={}; G={}; skipped=set()
def items(m):
    return {i for i,h in enumerate(reversed(format(int(m),'04b'))) if h=='1'}
def flags(m,a,b):
    A,B=items(int(m)%16),items(int(m)//16)
    return [not a<=A,len(B)>len(b),a<=A and len(B)>len(b)]
for p in sorted(Path('raw').glob('*.csv')):
    for row in csv.reader(p.open()):
        if row[0]=='SKIP':
            skipped.add(int(row[1]))
        elif row[0]=='R':
            _,s,t,v,arm,*r=row
            a0,a,b,af,bf=map(items,r[:5])
            held=a-a0
            for h in r[-1]:
                held=held.intersection(items(int(h,16)))
            D[int(s),v,arm]=dict(J=12.5*(len(af)+len(bf)),C=12.5*(len(held)+len(bf-b)),continuous=25*len(held),newB=25*len(bf-b))
        else:
            _,s,v,arm,i,o,y,*pairs=row
            assert len({h.split(':')[0] for h in pairs})==len(pairs)>=2
            a,b=items(int(o)%16),items(int(o)//16)
            full=flags(y,a,b)
            solos=[flags(h.split(':')[1],a,b) for h in pairs]
            only=[full[j] and max(col)==False for j,col in enumerate(zip(*solos))]
            good=all(h[2] for h in solos)
            G.setdefault(arm,[]).append(full+only+[good and not full[2],good])
seeds=sorted(set(range(84000,84256))-skipped)
n=0
for x,y,k,d,l,h,nz in list(csv.reader(open('paired.csv')))[1:]:
    if k not in ('J','C','continuous','newB'): continue
    z=[sum((D[s,v,x][k]-D[s,v,y][k])/2 for v in '01') for s in seeds]
    m=sum(z)/len(z)
    err=3.2*math.sqrt(sum((q-m)**2 for q in z)/(len(z)*(len(z)-1)))
    assert max(abs(a-float(b)) for a,b in zip([m,m-err,m+err],[d,l,h]))<1e-8
    n+=1
assert n==16
for line in open('summary.txt').read().split('lostU allSoloU\n')[1].splitlines():
    arm,events,missing,size,*counts=line.split()
    assert len(G[arm])==int(events) and int(events)+int(missing)==2*len(seeds)
    assert [sum(a) for a in zip(*G[arm])]==list(map(int,counts))
assert len(G)==6
print('OK',len(D),sum(map(len,G.values())),n)
