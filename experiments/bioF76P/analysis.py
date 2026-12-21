import csv,gzip,glob,statistics as st,math
from collections import defaultdict,Counter
counts=Counter();seen=set()
groups=defaultdict(lambda:defaultdict(list))
def bit(m,i):return (m>>i)&1
def pc(m):return m.bit_count()
def read(tag):
    k,*a=next(rows);assert k==tag
    return list(map(int,a))
def add(name,i,j,control):
    def values(a):
        n,e,m,b=T[a,i,r]
        u,v,_=Z[a]
        result=dict(success=bit(m,i),steps=n,edits=e,otherNet=pc(m)-pc(u)-bit(m,i),B_loss=pc(v&~b),B_net=pc(b)-pc(v))
        if j!=None:
            result.update(co=bit(m,j),both=bit(m,i)*bit(m,j),restNet=pc(m)-pc(u)-bit(m,i)-bit(m,j))
        return result
    for r in range(4):
        x,y=values(0),values(control)
        groups[name][seed].append((x,y))
for path in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(path,'rt') as f:
        rows=csv.reader(f)
        for k,*a in rows:
            assert k=='S'
            seed,typ,rev,I,A,R,F,br,bf,bi=map(int,a)
            key=(seed,typ,rev);assert key not in seen;seen.add(key)
            lost=[i for i in range(4) if bit(A&~R,i)]
            counts['conditions']+=1;counts['noLoss']+=not lost;counts['lost']+=len(lost)
            Z={};T={}
            for arm in range(3):
                idx,m,b,*scores=read('Z')
                assert idx==arm and m==[R,F,I][arm] and b==[br,bf,bi][arm]
                assert len(scores)==4 and all(bit(m,i)==((v>0)==(rev^(i//2)^(i%2))) for i,v in enumerate(scores))
                Z[arm]=m,b,scores
                for i in lost:
                    for r in range(4):
                        x,y,z,n,e,end,bend=read('T')
                        assert (x,y,z)==(arm,i,r)
                        assert (n==0)==bool(bit(m,i)) and 0<=n<=17 and (n<17)==bool(bit(end,i))
                        if not e:assert (end,bend)==(m,b)
                        T[arm,i,r]=n,e,end,bend
            common=[i for i in lost if not bit(F,i)]
            counts['common_histories']+=bool(common);counts['multi_histories']+=len(common)>=2
            def close(i):
                return pc(R)==pc(F) and abs(Z[0][2][i]-Z[1][2][i])<=4
            for i in lost:
                if not bit(I,i):add('cueI',i,None,2)
            for i in common:
                add('cue',i,None,1)
                if close(i):add('cueClose',i,None,1)
                for j in common:
                    if j==i:continue
                    add('pair',i,j,1)
                    add('same' if i+j==3 else 'opposite',i,j,1)
                    if close(i) and close(j):add('pairClose',i,j,1)
assert seen=={(s,t,v) for s in range(56000,56512) for t in (0,5) for v in (0,1)}
print(counts)
for name in ('cue','cueClose','cueI','pair','pairClose','same','opposite'):
    pool=groups[name]
    print(name,'seeds',len(pool),'units',sum(map(len,pool.values()))//4)
    if not pool:continue
    print('metric R control diff low high')
    for k in next(iter(pool.values()))[0][0]:
        a=[(st.mean(x[k] for x,y in g),st.mean(y[k] for x,y in g)) for g in pool.values()]
        diff=[x-y for x,y in a];m=st.mean(diff)
        h=3.2*st.stdev(diff)/len(diff)**.5 if len(diff)>1 else math.inf
        print(k,*('%.8f'%x for x in [st.mean(x for x,y in a),st.mean(y for x,y in a),m,m-h,m+h]))
