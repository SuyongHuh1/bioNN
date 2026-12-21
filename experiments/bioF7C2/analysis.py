import glob,csv,gzip,statistics as st,math
from collections import Counter,defaultdict
arms='NPLH';D=defaultdict(dict);pairs=defaultdict(list);counts=Counter();order={};pc=int.bit_count
def metrics(before,end,j):
    return [int(bool(before&~end)),pc(end)/4,(end>>j)&1,pc(before&~end),pc(end)-pc(before),pc(end)>pc(before)]
for path in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(path,'rt') as f:
        it=csv.reader(f)
        for tag,s,t,r,a,start in it:
            assert tag=='S';key=int(s),int(t),int(r)
            assert a not in D[key];m=int(start);c=Counter();seq=[]
            for h in range(128):
                k,j,*v=next(it);j=int(j);seq.append(j)
                assert ((m>>j)&1)==(k=='C')
                if k=='C':continue
                assert k=='E'
                end,u,tries,am,n,*q=map(int,v);e=q[:n];alt=q[n:]
                assert len(e)==n and len(alt)==(n if am>=0 else 0)
                assert 0<=end<16 and -1<=am<16
                for bundle in (e,alt):
                    assert len(set(x//4 for x in bundle))==len(bundle)
                    assert all(0<=x<16384 for x in bundle)
                risk=sum(bool(x%4) for x in e);stop={x//32 for x in e if x%4}
                local=sum(x//32 not in stop for x in e)
                expected={'N':n,'P':n-risk,'L':local,'H':0 if 2*risk>=n else n}
                assert u==expected[a] and (u or m==end)
                c['errors']+=1;c['attempts']+=n;c['edits']+=u;c['nonempty']+=n>0
                c['bundles2']+=n>=2;c['extraVetoEvents']+=local<n-risk;c['extraVetoLines']+=n-risk-local
                c['corrections']+=(end>>j)&1;c['lost']+=pc(m&~end);c['otherGain']+=pc(end&~m&~(1<<j))
                if a=='N' and n>=2:
                    counts['all']+=1;assert 1<=tries<=32
                    if am<0:assert tries==32;counts['unmatched']+=1
                    else:
                        other=sum(bool(x%4) for x in alt)
                        if e==alt:assert am==end;counts['identical']+=1
                        elif risk==other:counts['tie']+=1
                        elif not m:counts['noCorrect']+=1
                        else:
                            lo,hi=(end,am) if risk<other else (am,end)
                            pairs[int(s)].append((metrics(m,lo,j),metrics(m,hi,j)))
                            counts['usable']+=1
                else:assert tries==0 and am==-1
                m=end
            assert order.setdefault(key,(start,seq))==(start,seq)
            assert all(sorted(seq[k:k+4])==list(range(4)) for k in range(0,128,4))
            assert pc(m)-pc(int(start))==c['corrections']+c['otherGain']-c['lost']
            c['final']=pc(m)/4;c['perfect']=int(m==15);c['unchanged']=int(c['edits']==0)
            D[key][a]=c
assert set(D)=={(s,t,r) for s in range(60000,60128) for t in [0,5] for r in [0,1]}
assert all(set(g)==set(arms) for g in D.values())
assert counts['all']==sum(counts.values())-counts['all']
def ci(v):
    m=st.mean(v);h=3.2*st.stdev(v)/math.sqrt(len(v)) if len(v)>1 else math.inf
    return m,m-h,m+h,sum(x!=0 for x in v)
print('pair counts',counts,'seeds',len(pairs))
print('metric low random high low-random lower upper nonzero')
if pairs:
    for i,name in enumerate('damage accuracy fix lost net improve'.split()):
        x=[[st.mean(b[j][i] for b in g) for j in (0,1)] for g in pairs.values()]
        l,h=map(st.mean,zip(*x))
        print(name,l,(l+h)/2,h,*ci([(a-b)/2 for a,b in x]))
print('sums',*arms)
for name in 'perfect errors attempts edits nonempty bundles2 extraVetoEvents extraVetoLines corrections otherGain lost unchanged'.split():
    print(name,*(sum(g[a][name] for g in D.values()) for a in arms))
for name in ['final','perfect']:
    print('means',name,*(st.mean(g[a][name] for g in D.values()) for a in arms))
    for a,b in ['LN','LP','HN','PN']:
        dif=[st.mean(D[s,t,r][a][name]-D[s,t,r][b][name] for t in [0,5] for r in [0,1]) for s in range(60000,60128)]
        print(name,a+b,*ci(dif))
