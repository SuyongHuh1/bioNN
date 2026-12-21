import glob,csv,gzip,statistics as st,math
from collections import defaultdict,Counter
D=defaultdict(dict);order={};pc=int.bit_count;arms='NRLO'
pairs={a:defaultdict(list) for a in arms}
def ci(v):
    m=st.mean(v);h=3.2*st.stdev(v)/math.sqrt(len(v)) if len(v)>1 else math.inf
    return m,m-h,m+h,sum(t!=0 for t in v)
for file in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(file,'rt') as f:
        it=csv.reader(f)
        for tag,s,t,r,a,start in it:
            assert tag=='S';key=int(s),int(t),int(r)
            assert a not in D[key]
            m=seen=int(start);c=Counter();seq=[]
            for h in range(1,129):
                k,j,*data=next(it);j=int(j);seq.append(j)
                assert bool(m&(1<<j))==(k=='C')
                if k=='E':
                    p,q,tr,toss,used,n,*v=map(int,data)
                    x,y=v[:n],v[n:]
                    assert len(x)==n and len(y)==(n if q>=0 else 0)
                    assert 0<=p<16 and -1<=q<16 and (n or p==m)
                    for bundle in (x,y):
                        assert len(set(z//4 for z in bundle))==len(bundle)
                        assert all(0<=z<16384 for z in bundle)
                    c['wrong']+=1;c['edits']+=n
                    u=sum(z%4>0 for z in x);w=sum(z%4>0 for z in y)
                    choice=q>=0 and u!=w
                    assert toss in ((0,1) if choice else (-1,))
                    if n<2:assert tr==0 and q==-1;c['single' if n else 'empty']+=1
                    else:
                        assert 1<=tr<=32;c['multi']+=1
                        if q<0:assert tr==32;c['failed']+=1
                        elif x==y:assert p==q;c['same']+=1
                        elif u==w:c['tie']+=1
                        else:
                            c['options']+=1;c['alternate']+=used
                            c['lossDiff']+=pc(m&~p)!=pc(m&~q)
                            c['maskDiff']+=p!=q
                            if m:
                                lo,hi=(p,q) if u<w else (q,p)
                                def measures(z):return int(bool(m&~z)),pc(z)/4,(z>>j)&1,pc(m&~z)
                                pairs[a][int(s)].append((measures(lo),measures(hi)))
                    expected=0
                    if choice:
                        l1,l2=pc(m&~p),pc(m&~q)
                        expected={'N':0,'L':int(w<u),'R':toss,'O':toss if l1==l2 else int(l2<l1)}[a]
                    assert used==expected
                    end=q if used else p
                    c['fix']+=bool(end&(1<<j));c['refix']+=bool(end&seen&(1<<j))
                    c['other']+=pc(end&~m&~(1<<j));c['lost']+=pc(m&~end)
                    c['damage']+=bool(m&~end);c['improve']+=pc(end)>pc(m)
                    m=end;seen|=m
                else:assert k=='C' and not data
                if h%32==0:c['at'+str(h)]=pc(m)/4
            assert order.setdefault(key,(seq,start))==(seq,start)
            assert all(sorted(seq[b:b+4])==list(range(4)) for b in range(0,128,4))
            assert pc(m)-pc(int(start))==c['fix']+c['other']-c['lost']
            assert c['multi']==sum(c[k] for k in ['failed','same','tie','options'])
            c['final']=pc(m)/4;c['perfect']=int(m==15);c['opportunity']=int(c['options']>0)
            D[key][a]=c
assert set(D)=={(s,t,r) for s in range(61000,61128) for t in (0,5) for r in (0,1)}
assert all(set(v)==set(arms) for v in D.values())
print('sums',*arms)
for k in 'perfect wrong empty single multi failed same tie options opportunity alternate lossDiff maskDiff edits damage fix refix other lost improve'.split():
    print(k,*(sum(g[a][k] for g in D.values()) for a in arms))
for k in 'at32 at64 at96 final perfect edits lost'.split():
    print('means',k,*(st.mean(g[a][k] for g in D.values()) for a in arms))
    if k.startswith('at'):continue
    for a,b in ['LR','LN','OR','LO','RN']:
        vals=[st.mean(D[s,t,r][a][k]-D[s,t,r][b][k] for t in (0,5) for r in (0,1)) for s in range(61000,61128)]
        print(k,a+b,*ci(vals))
for a in arms:
    g=pairs[a];print('pairs',a,len(g),sum(map(len,g.values())))
    if not g:continue
    for i,k in enumerate(['damage','accuracy','fix','lost']):
        z=[(st.mean(lo[i] for lo,hi in obs),st.mean(hi[i] for lo,hi in obs)) for obs in g.values()]
        l,h=map(st.mean,zip(*z))
        print(a,k,l,(l+h)/2,h,*ci([(x-y)/2 for x,y in z]))
