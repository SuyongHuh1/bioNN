import csv, glob, sys, collections
from fractions import Fraction
import numpy as np
data=[]
counts=collections.Counter()
def finish():
    if excluded:
        counts[excluded]+=1
        return
    assert len(seen)==12 and len(results)==60
    assert all(len(d)==8 for d in edits)
    assert len({frozenset(d) for d in edits})==4
    V=np.array([results[r,k] for r in range(12) for k in range(5)]).reshape(12,5,4)
    train,test=V[:4].mean(0),V[4:].mean(0)
    scores=[train[:4,0],train[:4,3],[sum(d.values())/8 for d in edits]]
    picks=[max(priority,key=lambda k:s[k]) for s in scores]
    ties=[sum(x==max(s) for x in s) for s in scores]
    def group(v):
        return np.vstack([v[picks],v[:4].mean(0),v[4]])
    data.append((seed,typ,rev,base,picks,ties,group(train),group(test)))
    counts['eligible']+=1
for f in sorted(glob.glob('43???.csv')):
    seed=None
    for kind,*row in csv.reader(open(f)):
        a=list(map(int,row)) if kind!='X' else row
        if kind=='H':
            if seed is not None:finish()
            seed,typ,rev,base,_=a
            priority=list(map(int,row[4]))
            assert sorted(priority)==list(range(4))
            seen=set()
            excluded=None
            edits=[{} for _ in range(4)]
            results={}
        elif kind=='D':
            k,t,j,q,m,b,n=a
            assert not (base>>j)&1 and t<32
            if m==base and q>=0:
                assert q not in edits[k] and 0<=b<=n
                edits[k][q]=Fraction(b,n)
        elif kind=='X':excluded=row[0]
        elif kind=='R':
            r,key,_=a
            assert r==len(seen) and row[-1] not in seen
            assert all(sorted(row[-1][i:i+4])==list('0123') for i in range(0,16,4))
            seen.add(row[-1])
        elif kind=='E':
            k,num,*path=a
            assert len(path)==16 and (r,k) not in results
            A=all((m^base)&15==0 for m in path)
            B=(path[-1]>>4).bit_count()>(base>>4).bit_count()
            results[r,k]=[path[-1].bit_count()/8,A,B,A and B]
        else:raise ValueError(kind)
    finish()
assert sum(counts.values())==256 and len({d[:3] for d in data})==len(data)
print(counts)
arms=['J','S','Local','Random','I']
with open('choices.csv','x') as f:
    w=csv.writer(f)
    w.writerow('seed type rev base J S Local tiesJ tiesS tiesLocal'.split())
    for s,t,r,m,p,h,*_ in data:w.writerow([s,t,r,m,*p,*h])
for sub in (0,3):
    rows=[d for d in data if (d[3]&15).bit_count()>=sub]
    seeds=sorted(set(d[0] for d in rows))
    print('A>=',sub,len(rows),len(seeds),'ties',np.sum(np.array([d[5] for d in rows])>1,0),'all tied',np.sum(np.array([d[5] for d in rows])==4,0))
    for split in [6,7]:
        v=np.array([np.mean([d[split] for d in rows if d[0]==s],0) for s in seeds])
        print('selection' if split==6 else 'heldout','J A B S')
        for name,row in zip(arms,v.mean(0)):print(name,*row.round(6))
        if split==6:continue
        for k in range(3):
            for c in [3,4]:
                diff=v[:,k]-v[:,c]
                mean=diff.mean(0)
                width=3.2*diff.std(0,ddof=1)/np.sqrt(len(seeds))
                print(arms[k],arms[c],*(f'{x:.6f}[{x-y:.6f},{x+y:.6f}]' for x,y in zip(mean,width)))
