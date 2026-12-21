import csv, glob, collections
import numpy as np

counts=collections.Counter()
records=[]
choices=[]
def finish():
    if excluded:
        counts[excluded]+=1
        return
    assert len(seen)==24 and len(results)==240
    assert all(len(d)==8 for d in edits)
    assert len({frozenset(d) for d in edits})==4
    V=np.array([results[r,a,b,k] for r in range(12) for a in range(2)
                for b in range(2) for k in range(5)],float).reshape(12,4,5,4)
    stats={}
    for name,col in [('S',3),('J',0)]:
        for n in [4,12]:
            score=V[:n,0,:4,col].sum(0)
            pick=max(priority,key=lambda k:score[k])
            choices.append([seed,typ,rev,base,name,n,pick,*score])
            stats[name+str(n)]=V[:,:,pick].mean(0)
            stats[name+str(n)+'ties']=int((score==score.max()).sum())
    stats['T']=V[:,:,:4].mean((0,2))
    stats['I']=V[:,:,4].mean(0)
    records.append((seed,typ,rev,base,stats))
    counts['eligible']+=1

for f in sorted(glob.glob('44???.csv')):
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
            edits=[set() for _ in range(4)]
            results={}
        elif kind=='D':
            k,t,j,q,m,b,n=a
            assert not (base>>j)&1 and t<32
            if m==base and q>=0:
                assert q not in edits[k] and 0<=b<=n
                edits[k].add(q)
        elif kind=='X':excluded=row[0]
        elif kind=='R':
            r,i,key,_=a
            assert 2*r+i==len(seen) and row[-1] not in seen
            assert all(sorted(row[-1][j:j+4])==list('0123') for j in range(0,16,4))
            seen.add(row[-1])
        elif kind=='E':
            r,i,j,k,num,*path=a
            assert len(path)==16 and (r,i,j,k) not in results
            A=all((m^base)&15==0 for m in path)
            B=(path[-1]>>4).bit_count()>(base>>4).bit_count()
            results[r,i,j,k]=[path[-1].bit_count()/8,A,B,A and B]
        else:raise ValueError(kind)
    finish()
assert sum(counts.values())==256 and len({d[:3] for d in records})==len(records)
print(counts)
with open('choices.csv','x') as f:
    w=csv.writer(f)
    w.writerow('seed type rev base metric n pick score0 score1 score2 score3'.split())
    w.writerows(choices)

for sub in [0,3]:
    rows=[d for d in records if (d[3]&15).bit_count()>=sub]
    seeds=sorted(set(d[0] for d in rows))
    print('A>=',sub,'conditions',len(rows),'seeds',len(seeds))
    x={}
    for name in ['S12','S4','J12','J4','T','I']:
        x[name]=np.array([np.mean([d[4][name] for d in rows if d[0]==s],0) for s in seeds])
        if name not in ('T','I'):
            t=np.array([d[4][name+'ties'] for d in rows])
            print(name,'ties',sum(t>1),'all tied',sum(t==4))
        for i in (range(4) if name in ('S12','T','I') else [3]):
            print(name,format(i,'02b'),'J A B S',*x[name][:,i].mean(0).round(7))
    def report(label,v):
        m=v.mean()
        h=3.2*v.std(ddof=1)/np.sqrt(len(v))
        print(label,'%.7f [%.7f, %.7f]'%(m,m-h,m+h))
    g=(x['S12']-x['T'])[:,:,3]
    for i in range(4):report('G'+format(i,'02b'),g[:,i])
    report('G11_4',(x['S4']-x['T'])[:,3,3])
    report('12-4',(x['S12']-x['S4'])[:,3,3])
    report('shared_order',g[:,1]-g[:,3])
    report('shared_draw',g[:,2]-g[:,3])
    report('order-draw',g[:,1]-g[:,2])
    for name in ['S12','J12']:
        for ctrl in ['T','I']:
            for i,m in enumerate('JABS'):
                report(name+'-'+ctrl+' '+m,(x[name]-x[ctrl])[:,3,i])
