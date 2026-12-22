"""D10. 과제 구분 순열의 정확한 기대값과 셀 안 슬롯 순열의 민감도."""
from math import comb,sqrt
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import mean,stdev
import csv,sys
import numpy as np

@lru_cache(None)
def distribution(a,b,n):
    # 한 수신부에서 8칸 중 a칸, b칸을 뽑을 때 겹치는 개수
    if n==1:
        return np.array([comb(a,i)*comb(8-a,b-i)/comb(8,b) for i in range(min(a,b)+1)])
    return np.convolve(distribution(a,b,n//2),distribution(a,b,n-n//2))

def slots(x,y):
    hist=Counter((min(a,b),max(a,b)) for a,b in zip(x,y) if a*b)
    total=sum(x)+sum(y)
    if not total:return None
    d=np.array([1.])
    for (a,b),n in hist.items():
        d=np.convolve(d,distribution(a,b,n))
    idx=np.arange(len(d))
    assert abs(d.sum()-1)<1e-9 and abs((idx*d).sum()-sum(i*j for i,j in zip(x,y))/8)<1e-7
    return 100*float((d*idx/(total-idx)).sum())

# 한 활성 칸이 8행 중 k행에 있을 때 두 쪽 모두에서 관측될 확률
share=np.array([0]+[1-2*comb(8-k,4)/70 for k in range(1,9)])
pop=np.array([i.bit_count() for i in range(256)])
def activity(F):
    mat=np.frombuffer(b''.join(F),dtype=np.uint8).reshape(8,512)
    X,Y=np.bitwise_or.reduce(mat.reshape(2,4,512),axis=1)
    u=int(pop[X|Y].sum());i=int(pop[X&Y].sum())
    cnt=np.unpackbits(mat,axis=1).sum(axis=0)
    assert np.count_nonzero(cnt)==u
    return i,u,int(pop[X].sum()),int(pop[Y].sum()),100*float(share[cnt].sum())/u if u else None,slots(pop[X].tolist(),pop[Y].tolist()),1

def writes(W):
    pools=defaultdict(lambda:[0,0,Counter()])
    cells=[set(),set()]
    for h,trials in enumerate(W):
        for edges in trials:
            if not edges:continue
            assert len(set(edges))==len(edges)
            group=pools[len(edges)]
            group[h]+=1
            group[2].update(edges)
            cells[h].update(edges)
    X,Y=cells;u=len(X|Y);i=len(X&Y)
    pr={q:[1.,1.] for q in X|Y}
    for a,b,counts in pools.values():
        for q,n in counts.items():
            pr[q][0]*=comb(a,n)/comb(a+b,n)
            pr[q][1]*=comb(b,n)/comb(a+b,n)
    e=sum(1-x-y for x,y in pr.values())
    def sizes(Q):
        c=Counter(q//8 for q in Q)
        return [c[i] for i in range(512)]
    return i,u,len(X),len(Y),100*e/u if u else None,slots(sizes(X),sizes(Y)),int(any(a*b for a,b,_ in pools.values()))

def read(p):
    key=None
    for r in csv.reader(p.open()):
        if r[0]=='K':
            if key:yield key,F,W
            key=tuple(r[1:]);F={};W=[[() for j in range(128)] for i in range(2)]
        elif r[0]=='F':
            F[int(r[1]),int(r[2]),int(r[3])]=bytes.fromhex(r[4])
        else:
            assert r[0]=='W'
            W[int(r[1])][int(r[2])]=tuple(map(int,r[3:]))
    if key:yield key,F,W

def one(path):
    checks={};output={}
    for row in csv.reader(path.with_suffix('.csv').open()):
        tag=row[0]
        if tag in ('S','E'):
            checks[tuple(row[1:5]),tag+row[5] if tag=='S' else tag]=list(map(int,row[6:]))
        if tag=='R':
            checks[(row[1],row[2],row[4],row[3]),'totals']=list(map(int,row[10:12]))
    for k,F,W in read(path):
        assert checks[k,'totals']==[sum(map(len,t)) for t in W] and len(F)==16
        z={}
        for name in ('act','edit'):
            for j in [0,1]:
                if name=='act':
                    v=activity([F[j*256,h,r] for h in range(2) for r in range(4)])
                    ref=checks[k,'S'+str(j*256)][:2]
                else:
                    v=writes([t[64*j:64*j+64] for t in W])
                    ref=checks[k,'E'][2+j*2:4+j*2]
                i,u,a,b,null,slot,mix=v
                assert ref==[i,u] and a+b==i+u,(k,v,ref)
                raw=100*i/u if u else None
                for field,y in zip(('i','u','a','b','null','slot','mix','raw','excess','adjusted'),(*v,raw,raw-null if u else None,raw-slot if u else None)):
                    z[name+str(j)+field]=y
            for field in ['raw','null','slot','excess','adjusted']:
                x,y=[z[name+str(j)+field] for j in [0,1]]
                z[name+'D'+field]=None if x is None or y is None else y-x
        output[k]=z
    assert len(output)==sum(t=='totals' for k,t in checks)
    return output

def report(folder):
    paths=sorted(Path(folder).glob('*.trace'))
    assert len(paths)==32
    R={}
    for path in paths:R.update(one(path))
    lo=85000 if folder=='replay' else 86000
    levels=[0,40,204,512,1024,2048]
    expected={(str(s),str(c),arm,str(v)) for s in range(lo,lo+64) for c in levels+[-q for q in levels[1:]] for arm in ('dup16','div16') for v in (0,1)}
    skips={r[1] for p in paths for r in csv.reader(p.with_suffix('.csv').open()) if r[0]=='SKIP'}
    assert set(R)=={k for k in expected if k[0] not in skips}
    with open(folder+'.metrics.csv','w') as f:
        w=csv.writer(f);w.writerow(['seed','wiring','arm','rev',*next(iter(R.values()))])
        for k,z in R.items():w.writerow([*k,*z.values()])
    print(folder,len(R),len(skips))
    for j in '01':
        print('unmixable',j,sum(not r['edit'+j+'mix'] for r in R.values()),'including empty',sum(not r['edit'+j+'u'] for r in R.values()))
    def summary(label,vals):
        groups=defaultdict(list)
        for k,y in vals:groups[k[0]].append(y)
        v=[mean(t) for t in groups.values()]
        n=len(v);nz=sum(abs(x)>1e-10 for x in v)
        if n<2:print(label,n);return
        m=mean(v);h=3.5*stdev(v)/sqrt(n)
        print(label,sum(map(len,groups.values())),n,nz,*[round(x,5) for x in (m,m-h,m+h)],'desc' if n<32 or nz<10 else '+' if m>h else '-' if m< -h else '?')
        if folder=='replay' and label in ('actDraw','editDraw'):
            assert abs(m-(33.6846 if label=='actDraw' else -1.9900))<0.0001
    for name in ['act','edit']:
        usable=[(k,r) for k,r in R.items() if r[name+'Draw']!=None]
        for suffix in ['Draw','Dnull','Dexcess','Dslot','Dadjusted']+[j+f for j in '01' for f in ['raw','null','excess','a','b']]:
            summary(name+suffix,[(k,r[name+suffix]) for k,r in usable])
        for arm in ('dup16','div16','common','mixed'):
            def keep(k,r):
                if arm=='common':return r['actDraw']!=None and r['editDraw']!=None
                if arm=='mixed':return r['edit0mix'] and r['edit1mix']
                return k[2]==arm
            summary(name+'_'+arm,[(k,r[name+'Dexcess']) for k,r in usable if keep(k,r)])
if __name__=='__main__':report(sys.argv[1])
