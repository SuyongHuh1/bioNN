import csv,glob,collections
import numpy as np
from functools import reduce
from operator import and_,or_
counts=collections.Counter()
rows=[]
names="J S P B K same lost_any lost_end fixed_any fixed_end".split()
def finish():
    if excluded:
        counts[excluded]+=1
        return
    assert len(seen)==24 and len(V)==120 and len({frozenset(u) for u in used})==4
    assert all(len(u)==8 for u in used)
    v=np.array([V[i,r,k] for i in range(2) for r in range(12) for k in range(5)]).reshape(2,12,5,-1)
    scores=v[0,:,:4,0].sum(0)*8
    pick=max(priority,key=lambda k:scores[k])
    t=v[1].mean(0)
    rows.append((seed,typ,rev,m,pick,*scores,np.array([t[pick],t[:4].mean(0),t[4]])))
    counts['eligible']+=1

for f in sorted(glob.glob('45???.csv')):
    seed=None
    for kind,*a in csv.reader(open(f)):
        if kind=='H':
            if seed is not None:finish()
            seed,typ,rev,m=map(int,a[:4])
            assert int(f[:5])==seed
            priority=list(map(int,a[4]))
            assert sorted(priority)==list(range(4))
            V={}
            seen=set()
            used=[set() for _ in range(4)]
            excluded=None
        elif kind=='D':
            k,t,j,q,y,b,n=map(int,a)
            assert t<32 and not m&(1<<j)
            if q>=0 and y==m:
                assert q not in used[k]
                used[k].add(q)
        elif kind=='X':excluded=a[0]
        elif kind=='R':
            assert len(seen)==int(a[0])*2+int(a[1]) and a[-1] not in seen
            assert all(sorted(a[-1][j:j+4])==list('0123') for j in range(0,16,4))
            seen.add(a[-1])
        elif kind=='E':
            r,i,j,k,num,*p=map(int,a)
            assert i==j and (i,r,k) not in V and len(p)==16
            start=m&15
            la=(start&~reduce(and_,p)).bit_count()
            le=(start&~p[-1]).bit_count()
            fa=(~start&15&reduce(or_,p)).bit_count()
            fe=(~start&15&p[-1]).bit_count()
            assert le<=la and fe<=fa and start.bit_count()-le+fe==(p[-1]&15).bit_count()
            same=la+fa==0
            P=la==0
            B=(p[-1]>>4).bit_count()>(m>>4).bit_count()
            V[i,r,k]=[p[-1].bit_count()/8,same and B,P,B,P and B,same,la,le,fa,fe]
        else:raise ValueError(kind)
    finish()
assert sum(counts.values())==640 and len(set(x[:3] for x in rows))==len(rows)
print(counts)
with open('choices.csv','x') as f:
    w=csv.writer(f)
    w.writerow('seed type rev base pick score0 score1 score2 score3'.split())
    w.writerows(x[:-1] for x in rows)
for sub in (0,3):
    z=[x for x in rows if (x[3]&15).bit_count()>=sub]
    seeds=sorted(set(x[0] for x in z))
    print('A>=',sub,'conditions',len(z),'seeds',len(seeds),'ties',sum(x[5:9].count(max(x[5:9]))>1 for x in z))
    a=np.array([np.mean([x[-1] for x in z if x[0]==s],0) for s in seeds])
    print('metric selected T I deltaT lowT highT deltaI lowI highI')
    for j,name in enumerate(names):
        out=list(a[:,:,j].mean(0))
        for c in [1,2]:
            d=a[:,0,j]-a[:,c,j]
            h=3.2*d.std(ddof=1)/np.sqrt(len(seeds))
            out.extend([d.mean(),d.mean()-h,d.mean()+h])
        print(name,*('%.8f'%b for b in out))
