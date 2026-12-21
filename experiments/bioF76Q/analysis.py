"""F7-6Q, equal seed weight. Unit counts exclude random repeats."""
from collections import defaultdict,Counter
import gzip,csv,glob,math,statistics as st
pool=defaultdict(lambda:defaultdict(list))
seen=set();cnt=Counter()
def bit(m,i):return m>>i&1
def read(tag):
    k,*a=next(it);assert k==tag
    return list(map(int,a))
def response(arm,i):
    m,b,ae,an,be,bn,*scores=Z[arm]
    assert not bit(m,i)
    fields=[]
    for rep in range(4):
        n,e,end,y=T[arm,i,rep]
        fields.append((n,n<17,e,end.bit_count()-m.bit_count()-bit(end,i),y.bit_count()-b.bit_count(),ae,an,be,bn,abs(scores[i])))
    return list(map(st.mean,zip(*fields)))
for file in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(file,'rt') as f:
        it=csv.reader(f)
        for k,*a in it:
            assert k=='S'
            seed,t,rev,I,A,C,ma,mc,cues=map(int,a)
            key=(seed,t,rev);assert key not in seen;seen.add(key)
            Z={};T={}
            for arm in range(3):
                u,m,b,*other=read('Z')
                assert u==arm and len(other)==8
                Z[arm]=[m,b,*other]
                for i,v in enumerate(other[-4:]):
                    assert bit(m,i)==((v>0)==(rev^(i>>1)^(i&1)))
                for i in range(4):
                    if not bit(cues,i):continue
                    for rep in range(4):
                        u,j,h,n,e,end,y=read('T')
                        assert (u,j,h)==(arm,i,rep) and 0<=n<=17 and e>=0
                        assert (n==0)==bit(m,i) and bit(end,i)==(n<17)
                        if not e:assert (m,b)==(end,y)
                        T[arm,i,rep]=n,e,end,y
            assert cues==15&~(I|Z[0][0]|Z[2][0])
            if not rev:prev=Z
            else:
                for i,j in [(0,1),(1,0),(2,2)]:
                    assert Z[i][0]==15-prev[j][0] and Z[i][1:]==prev[j][1:]
            cnt['conditions']+=1;cnt['noEligible']+=not cues
            for i in range(4):
                if not bit(cues,i):continue
                cnt['eligible']+=1
                def close(arms):
                    scores=[Z[arm][6+i] for arm in arms]
                    return len({Z[arm][0].bit_count() for arm in arms})==1 and max(scores)-min(scores)<=4
                x=response(0,i);y=response(2,i)
                if bit(A,i):
                    pool['P'][seed].append((x,y))
                    if close([0,2]):pool['Pclose'][seed].append((x,y))
                if bit(Z[1][0],i):
                    cnt['C_already_correct_in_P']+=bit(A,i)
                    continue
                row=x,response(1,i),y
                pool['Qrelaxed'][seed].append(row)
                if not bit(A,i):
                    pool['QnotAcquired'][seed].append(row);continue
                pool['Q'][seed].append(row)
                if close([0,1,2]):pool['Qclose'][seed].append(row)
                status='CwrongAtEnd' if not bit(C,i) else ('CwrongThenRight' if bit(mc,i) else 'CnoObservedError')
                cnt[status]+=1
                pool[status][seed].append(row)
assert seen=={(s,t,r) for s in range(57000,57512) for t in (0,5) for r in (0,1)}
print(cnt)
def ci(x):
    m=st.mean(x);h=3.2*st.stdev(x)/len(x)**.5 if len(x)>1 else math.inf
    return [m,m-h,m+h]
for name in ['P','Pclose','Q','Qclose','Qrelaxed','QnotAcquired','CwrongAtEnd','CwrongThenRight','CnoObservedError']:
    p=pool[name];width=2 if name[0]=='P' else 3
    print(name,'seeds',len(p),'cues',sum(map(len,p.values())))
    if not p:continue
    print('metric R F RF low high' if width==2 else 'metric R C F RF low high RC low high CF low high')
    for idx,k in enumerate('steps success edits other_A_net B_net A_err A_edits B_err B_edits abs_score'.split()):
        rows=[[st.mean(z[arm][idx] for z in units) for arm in range(width)] for units in p.values()]
        vals=list(map(st.mean,zip(*rows)))
        for i,j in ([(0,1)] if width==2 else [(0,2),(0,1),(1,2)]):
            vals.extend(ci([r[i]-r[j] for r in rows]))
        print(k,*('%.9f'%v for v in vals))
