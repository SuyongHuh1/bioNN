import os
import csv, gzip, hashlib, random, statistics as st, math
from pathlib import Path
from collections import Counter, defaultdict

def label(m,p):
    return 'D' if m & ~p else 'U' if m!=p else 'Z'

def records(i):
    root=Path('../bioF7C'+str(i))
    seen=set()
    for line in (root/'raw.sha256').read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha
        with gzip.open(root/name,'rt') as f:
            rows=csv.reader(f)
            for tag,s,t,r,a,m in rows:
                assert tag=='S'
                key=int(s),int(t),int(r)
                m=int(m)
                if a=='N':
                    assert key not in seen
                    seen.add(key)
                for h in range(128):
                    k,j,*v=next(rows)
                    if a!='N': continue
                    assert bool(m & (1<<int(j)))==(k=='C')
                    if k=='C': continue
                    assert k=='E'
                    p=int(v[0])
                    n=int(v[i+2])
                    x=list(map(int,v[i+3:i+3+n]))
                    assert len(x)==n and 0<=p<16
                    if i>2: assert v[4]=='0'
                    if i==4: assert v[5]=='0'
                    if n: yield key,n,label(m,p),int(2*sum(q%4>0 for q in x)>=n)
                    else: assert p==m
                    m=p
    start=58000+1000*i
    assert seen=={(s,t,r) for s in range(start,start+128) for t in (0,5) for r in (0,1)}

def analyze(ids,seed):
    print('sample',ids)
    counts=defaultdict(Counter)
    groups=defaultdict(list)
    for i in ids:
        for key,n,c,b in records(i):
            s,t,r=key
            counts[s][c,n,0]+=1
            counts[s][c,n,1]+=b
            if c=='U': groups[t,r,n].append((key,b))
    total=sum(counts.values(),Counter())
    for cs in ['D','U','Z','UZ']:
        a,b=[sum(v for (c,n,k),v in total.items() if c in cs and k==j) for j in (0,1)]
        print(cs,b,a,round(b/a,6))
    sizes=sorted({n for c,n,k in total})
    def diff(data,x,y,match):
        rows=[]
        for n in sizes:
            a,b,c,d=[data[z,n,j] for z in (x,y) for j in (0,1)]
            if match and min(a,c)==0: continue
            rows.append((a,b,c,d))
        if not match: rows=[tuple(map(sum,zip(*rows)))]
        weight=sum(min(a,c) for a,b,c,d in rows)
        return sum(min(a,c)*(b/a-d/c) for a,b,c,d in rows)/weight,weight
    for pair in ('DU','DZ','UZ'):
        for match in (False,True):
            delta,w=diff(total,*pair,match)
            jack=[diff(total-v,*pair,match)[0] for v in counts.values()]
            se=st.pstdev(jack)*math.sqrt(len(jack)-1)
            support=[sum(any(c==z and k==0 and (not match or total[other,n,0]) for c,n,k in v) for v in counts.values()) for z,other in (pair,pair[::-1])]
            print(pair,'size' if match else 'all',support,'weight',w if match else '-',*[round(x,6) for x in (delta,delta-3.2*se,delta+3.2*se)])
    rng=random.Random(seed)
    opp=Counter()
    blocked=Counter()
    strata=[]
    for items in groups.values():
        keys=[key for key,b in items]
        opp.update(keys)
        blocked.update(key for key,b in items if b)
        strata.append((keys,sum(b for key,b in items)))
    def pairs(v): return sum(x*(x-1)//2 for x in v.values())
    obs=pairs(blocked)
    null=[]
    for _ in range(1999):
        v=Counter()
        for keys,k in strata: v.update(rng.sample(keys,k))
        null.append(pairs(v))
    print('U paths >=2 opportunities, >=2 blocked, pairs, null mean, p',sum(x>=2 for x in opp.values()),sum(x>=2 for x in blocked.values()),obs,st.mean(null),(1+sum(x>=obs for x in null))/2000)

analyze([2],64006)
analyze([3,4],64007)
def replay():
    steps=0
    ct=Counter()
    for line in gzip.open(os.environ['MASKS'],'rt'):
        a,m,f,e,k,u=line.split()
        assert a=="LH"[(steps//128)%2]
        steps+=1
        m,f,e,k,u=map(int,(m,f,e,k,u))
        assert 0<=u<=k and (u!=k or f==e) and (u or m==e)
        if not k: continue
        mode='allow' if u==k else 'partial' if u else 'stop'
        ct[a,mode,label(m,f),label(m,e)]+=1
    assert steps==131072
    print('arm action full actual count')
    for key in sorted(ct): print(*key,ct[key])
if __name__=='__main__' and '--primary' not in __import__('sys').argv: replay()
